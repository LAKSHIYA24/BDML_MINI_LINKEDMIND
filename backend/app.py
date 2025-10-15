from flask import Flask, request, jsonify, render_template, session, redirect, url_for, flash
from flask_cors import CORS
import os
import json
import time
from datetime import datetime
import hashlib
from werkzeug.utils import secure_filename
# Try to import PyPDF2, fall back if not available
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠️  PyPDF2 not available. PDF upload will be disabled.")
import io
from .model_simple import ResumeAnalyzer, BioGenerator
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), '..', 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), '..', 'static')
)
app.secret_key = 'linkedmind_secret_key_2024'
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt'} if not PDF_AVAILABLE else {'pdf', 'txt'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

# Create uploads directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# User storage (in production, use a proper database)
users_file = 'users.json'

def load_users():
    """Load users from JSON file"""
    if os.path.exists(users_file):
        with open(users_file, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    """Save users to JSON file"""
    with open(users_file, 'w') as f:
        json.dump(users, f, indent=2)

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file):
    """Extract text from PDF file"""
    if not PDF_AVAILABLE:
        return "PDF processing not available. Please upload a text file instead."
    
    try:
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        logger.error(f"Error extracting PDF text: {str(e)}")
        return None

def extract_text_from_txt(file):
    """Extract text from TXT file"""
    try:
        return file.read().decode('utf-8')
    except Exception as e:
        logger.error(f"Error reading text file: {str(e)}")
        return None

# Initialize ML models
try:
    resume_analyzer = ResumeAnalyzer()
    bio_generator = BioGenerator()
    logger.info("ML models loaded successfully")
except Exception as e:
    logger.error(f"Error loading ML models: {str(e)}")
    resume_analyzer = None
    bio_generator = None

@app.route('/')
def index():
    """Home page"""
    if 'user_id' in session:
        return render_template('dashboard.html')
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        users = load_users()
        hashed_password = hash_password(password)
        
        if email in users and users[email]['password'] == hashed_password:
            session['user_id'] = email
            session['username'] = users[email]['name']
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """User registration"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('signup.html')
        
        users = load_users()
        
        if email in users:
            flash('Email already registered', 'error')
            return render_template('signup.html')
        
        # Create new user
        users[email] = {
            'name': name,
            'password': hash_password(password),
            'created_at': datetime.now().isoformat(),
            'resumes': []
        }
        
        save_users(users)
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('index'))

@app.route('/upload', methods=['POST'])
def upload_resume():
    """Upload and analyze resume"""
    if 'user_id' not in session:
        return jsonify({'error': 'Please login first'}), 401
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Please upload PDF or TXT files only.'}), 400
    
    # Check file size
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    
    if file_size > MAX_FILE_SIZE:
        return jsonify({'error': 'File too large. Maximum size is 16MB.'}), 400
    
    try:
        start_time = time.time()
        
        # Extract text based on file type
        if file.filename.lower().endswith('.pdf'):
            text = extract_text_from_pdf(file)
        else:
            text = extract_text_from_txt(file)
        
        if not text or len(text.strip()) < 50:
            return jsonify({'error': 'Could not extract sufficient text from the file'}), 400
        
        # Analyze resume if models are available
        if resume_analyzer and bio_generator:
            # Predict job roles
            predicted_roles = resume_analyzer.predict_roles(text)
            
            # Generate bio
            generated_bio = bio_generator.generate_bio(text, predicted_roles[0]['role'] if predicted_roles else 'Professional')
            
            processing_time = time.time() - start_time
            
            # Save to user's resume history
            users = load_users()
            if session['user_id'] in users:
                users[session['user_id']]['resumes'].append({
                    'filename': file.filename,
                    'uploaded_at': datetime.now().isoformat(),
                    'predicted_roles': predicted_roles,
                    'generated_bio': generated_bio,
                    'processing_time': processing_time
                })
                save_users(users)
            
            return jsonify({
                'success': True,
                'predicted_roles': predicted_roles,
                'generated_bio': generated_bio,
                'processing_time': round(processing_time, 2),
                'text_length': len(text),
                'tokens_processed': len(text.split())  # Approximate token count
            })
        else:
            return jsonify({'error': 'ML models not available. Please try again later.'}), 500
            
    except Exception as e:
        logger.error(f"Error processing resume: {str(e)}")
        return jsonify({'error': 'An error occurred while processing your resume'}), 500

@app.route('/generate_bio', methods=['POST'])
def generate_bio():
    """Generate a new bio based on role and skills"""
    if 'user_id' not in session:
        return jsonify({'error': 'Please login first'}), 401
    
    data = request.get_json()
    role = data.get('role', 'Professional')
    skills = data.get('skills', '')
    
    if bio_generator:
        try:
            new_bio = bio_generator.generate_bio(skills, role)
            return jsonify({
                'success': True,
                'generated_bio': new_bio
            })
        except Exception as e:
            logger.error(f"Error generating bio: {str(e)}")
            return jsonify({'error': 'Error generating bio'}), 500
    else:
        return jsonify({'error': 'Bio generator not available'}), 500

@app.route('/history')
def history():
    """Get user's resume analysis history"""
    if 'user_id' not in session:
        return jsonify({'error': 'Please login first'}), 401
    
    users = load_users()
    if session['user_id'] in users:
        return jsonify({
            'success': True,
            'resumes': users[session['user_id']]['resumes']
        })
    else:
        return jsonify({'error': 'User not found'}), 404

@app.route('/save_analysis', methods=['POST'])
def save_analysis():
    """Explicitly save an analysis result from the client"""
    if 'user_id' not in session:
        return jsonify({'error': 'Please login first'}), 401

    data = request.get_json() or {}
    required_keys = ['filename', 'predicted_roles', 'generated_bio', 'processing_time']
    if not all(k in data for k in required_keys):
        return jsonify({'error': 'Missing analysis fields'}), 400

    users = load_users()
    user = users.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404

    # Avoid duplicate entries by filename+timestamp if provided
    entry = {
        'filename': data.get('filename', 'uploaded.txt'),
        'uploaded_at': datetime.now().isoformat(),
        'predicted_roles': data['predicted_roles'],
        'generated_bio': data['generated_bio'],
        'processing_time': data.get('processing_time', 0)
    }
    user.setdefault('resumes', []).append(entry)
    save_users(users)

    return jsonify({'success': True})

@app.route('/export', methods=['GET'])
def export_history():
    """Export user's analysis history in JSON or CSV format"""
    if 'user_id' not in session:
        return jsonify({'error': 'Please login first'}), 401

    export_format = request.args.get('format', 'json').lower()
    users = load_users()
    user = users.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404

    resumes = user.get('resumes', [])

    if export_format == 'json':
        return jsonify({'success': True, 'resumes': resumes})

    # CSV export
    import csv
    from io import StringIO

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['filename', 'uploaded_at', 'role_1', 'conf_1', 'role_2', 'conf_2', 'role_3', 'conf_3', 'generated_bio', 'processing_time'])
    for r in resumes:
        roles = r.get('predicted_roles', [])
        row = [
            r.get('filename', ''),
            r.get('uploaded_at', ''),
            roles[0]['role'] if len(roles) > 0 else '',
            roles[0]['confidence'] if len(roles) > 0 else '',
            roles[1]['role'] if len(roles) > 1 else '',
            roles[1]['confidence'] if len(roles) > 1 else '',
            roles[2]['role'] if len(roles) > 2 else '',
            roles[2]['confidence'] if len(roles) > 2 else '',
            r.get('generated_bio', ''),
            r.get('processing_time', '')
        ]
        writer.writerow(row)

    csv_data = output.getvalue()
    output.close()
    return (
        csv_data,
        200,
        {
            'Content-Type': 'text/csv; charset=utf-8',
            'Content-Disposition': 'attachment; filename="linkedmind_history.csv"'
        }
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
