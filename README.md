# LinkedMind – Smart LinkedIn Analyzer

A full-stack AI web application that analyzes resumes and provides intelligent job role predictions with professional bio generation using advanced machine learning models.

## 🚀 Features

- **Smart Resume Analysis**: Upload PDF or text resumes for AI-powered analysis
- **Job Role Predictions**: Get top 3 job role recommendations with confidence scores
- **Professional Bio Generation**: Automatically generate LinkedIn-style professional bios
- **User Authentication**: Secure login/signup system with session management
- **Analysis History**: Track your resume analysis history and career progression
- **Modern UI**: LinkedIn-inspired design with smooth animations and responsive layout
- **Real-time Processing**: Live progress tracking during resume analysis

## 🧱 Tech Stack

- **Backend**: Python Flask
- **Machine Learning**:
  - Lightweight keyword-based role prediction (no heavy deps)
  - NLTK for minimal text preprocessing
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **File Processing**: PyPDF2 for PDF text extraction
- **Data Storage**: JSON-based local storage (easily extensible to databases)

## 📁 Project Structure

```
LinkedMind/
├── backend/
│   ├── __init__.py         # Package entry
│   ├── app.py              # Flask app
│   └── model_simple.py     # Lightweight keyword-based analyzer
├── static/
│   ├── styles.css          # Main stylesheet
│   └── script.js           # Frontend JavaScript
├── templates/
│   ├── index.html          # Landing page
│   ├── login.html          # Login page
│   ├── signup.html         # Registration page
│   └── dashboard.html      # Main dashboard
├── UpdatedResumeDataSet.csv # Training dataset
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Quick Start (One command)
```bash
py -m pip install -r requirements.txt && py -m backend.app
```

### Option 2: Manual Installation

#### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd LinkedMind
```

#### Step 2: Install Dependencies
#### Step 1: Install dependencies
```bash
py -m pip install -r requirements.txt
```

#### Step 2: Run the application
```bash
py -m backend.app
```

The application will be available at `http://localhost:5000`

### Troubleshooting Installation Issues
If you encounter build errors with PyTorch or Transformers:
1. Use the simple installation: `python install_simple.py`
2. The app will use template-based bio generation instead of AI models
3. All other features (resume analysis, predictions) will work normally

## 🎯 Usage

### 1. Create an Account
- Visit the homepage and click "Sign Up"
- Fill in your details and create an account
- Login with your credentials

### 2. Upload Resume
- Go to the dashboard
- Drag and drop your resume (PDF or TXT) or click to browse
- Wait for the AI analysis to complete

### 3. View Results
- See your top 3 job role predictions with confidence scores
- Read your AI-generated professional bio
- Save or regenerate the bio as needed

### 4. Track Progress
- View your analysis history
- Monitor your career progression
- Check your profile statistics

## 🤖 AI Models

### Resume Role Prediction
- **Approach**: Keyword-based matching (robust fallback that requires no build tools)
- **Output**: Top 3 job roles with confidence scores

### Bio Generation
- **Approach**: High-quality templates conditioned on role and skills

## 📊 Dataset

The application uses a resume dataset with the following categories:
- Data Science
- Python Developer
- Web Designing
- HR
- Hadoop
- Blockchain
- ETL Developer
- Operations
- Data Analytics
- DevOps Engineer

## 🔧 Configuration

### File Upload Settings
- **Max file size**: 16MB
- **Supported formats**: PDF, TXT
- **Upload directory**: `uploads/` (auto-created)

### Model Settings
- **Vectorizer**: TF-IDF with 5000 features
- **N-gram range**: (1, 2)
- **Classification**: Logistic Regression
- **Bio generation**: DistilGPT2 with temperature 0.7

## 🎨 UI Features

### Responsive Design
- Mobile-first approach
- LinkedIn-inspired color scheme
- Smooth animations and transitions
- Interactive elements with hover effects

### Animations
- Floating cards with CSS animations
- Progress bars with smooth transitions
- Typing effect for generated bios
- Scroll-triggered animations

### User Experience
- Drag and drop file upload
- Real-time progress tracking
- Error handling with user-friendly messages
- Loading states and spinners

## 🔒 Security Features

- Password hashing with SHA256
- Session-based authentication
- File type validation
- File size limits
- Input sanitization

## 🚀 Deployment

### Local Development
```bash
python backend/app.py
```

### Production Deployment
For production deployment, consider:
- Using a production WSGI server (Gunicorn)
- Setting up a proper database (PostgreSQL, MongoDB)
- Implementing environment variables for configuration
- Adding SSL/HTTPS
- Setting up proper logging

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Hugging Face for the Transformers library
- Scikit-learn for machine learning utilities
- NLTK for natural language processing
- The open-source community for various tools and libraries

## 📞 Support

If you encounter any issues or have questions:
1. Check the troubleshooting section below
2. Review the code comments for implementation details
3. Create an issue in the repository

## 🔧 Troubleshooting

### Common Issues

**Model Loading Errors**
- Ensure all dependencies are installed correctly
- Check if NLTK data is downloaded
- Verify the dataset file is present

**File Upload Issues**
- Check file size (max 16MB)
- Ensure file format is PDF or TXT
- Verify uploads directory permissions

**Performance Issues**
- Models are loaded on startup - first request may be slower
- Consider using a GPU for faster inference
- Implement model caching for better performance

---

**LinkedMind** - Transforming careers with AI-powered insights! 🧠✨
