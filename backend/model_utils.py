import pandas as pd
import numpy as np
import joblib
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import os
import logging
import random

# Try to import scikit-learn, fall back if not available
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import LabelEncoder
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("⚠️  scikit-learn not available. Using fallback methods.")

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

logger = logging.getLogger(__name__)

class ResumeAnalyzer:
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.label_encoder = None
        self.job_categories = []
        self.load_or_train_model()
    
    def preprocess_text(self, text):
        """Clean and preprocess text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Tokenize and remove stopwords
        try:
            tokens = word_tokenize(text)
            stop_words = set(stopwords.words('english'))
            tokens = [token for token in tokens if token not in stop_words and len(token) > 2]
            return ' '.join(tokens)
        except:
            return text
    
    def load_or_train_model(self):
        """Load existing model or train new one"""
        if not SKLEARN_AVAILABLE:
            logger.info("scikit-learn not available. Using fallback prediction system.")
            self.job_categories = [
                'Data Science', 'Python Developer', 'Web Designing', 
                'HR', 'Hadoop', 'Blockchain', 'ETL Developer', 
                'Operations', 'Data Analytics', 'DevOps Engineer'
            ]
            return
            
        model_path = 'resume_model.pkl'
        vectorizer_path = 'resume_vectorizer.pkl'
        encoder_path = 'resume_encoder.pkl'
        
        if os.path.exists(model_path) and os.path.exists(vectorizer_path) and os.path.exists(encoder_path):
            try:
                self.model = joblib.load(model_path)
                self.vectorizer = joblib.load(vectorizer_path)
                self.label_encoder = joblib.load(encoder_path)
                logger.info("Loaded existing resume analysis model")
                return
            except Exception as e:
                logger.warning(f"Error loading existing model: {str(e)}")
        
        # Train new model
        self.train_model()
    
    def train_model(self):
        """Train the resume classification model"""
        if not SKLEARN_AVAILABLE:
            logger.info("scikit-learn not available. Using fallback prediction system.")
            self.job_categories = [
                'Data Science', 'Python Developer', 'Web Designing', 
                'HR', 'Hadoop', 'Blockchain', 'ETL Developer', 
                'Operations', 'Data Analytics', 'DevOps Engineer'
            ]
            return
            
        try:
            # Load the dataset
            df = pd.read_csv('UpdatedResumeDataSet.csv')
            
            # Clean the data
            df = df.dropna()
            df['Resume'] = df['Resume'].apply(self.preprocess_text)
            
            # Get unique categories
            self.job_categories = df['Category'].unique().tolist()
            
            # Prepare features and labels
            X = df['Resume']
            y = df['Category']
            
            # Encode labels
            self.label_encoder = LabelEncoder()
            y_encoded = self.label_encoder.fit_transform(y)
            
            # Vectorize text
            self.vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
            X_vectorized = self.vectorizer.fit_transform(X)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X_vectorized, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
            )
            
            # Train model
            self.model = LogisticRegression(max_iter=1000, random_state=42)
            self.model.fit(X_train, y_train)
            
            # Save model
            joblib.dump(self.model, 'resume_model.pkl')
            joblib.dump(self.vectorizer, 'resume_vectorizer.pkl')
            joblib.dump(self.label_encoder, 'resume_encoder.pkl')
            
            # Calculate accuracy
            accuracy = self.model.score(X_test, y_test)
            logger.info(f"Resume analysis model trained with accuracy: {accuracy:.3f}")
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            # Fallback to a simple rule-based system
            self.job_categories = [
                'Data Science', 'Python Developer', 'Web Designing', 
                'HR', 'Hadoop', 'Blockchain', 'ETL Developer', 
                'Operations', 'Data Analytics', 'DevOps Engineer'
            ]
    
    def predict_roles(self, resume_text):
        """Predict job roles for a resume"""
        try:
            if self.model is None:
                return self.fallback_prediction(resume_text)
            
            # Preprocess text
            processed_text = self.preprocess_text(resume_text)
            
            # Vectorize
            text_vector = self.vectorizer.transform([processed_text])
            
            # Predict probabilities
            probabilities = self.model.predict_proba(text_vector)[0]
            
            # Get top 3 predictions
            top_indices = np.argsort(probabilities)[-3:][::-1]
            
            results = []
            for idx in top_indices:
                role = self.label_encoder.inverse_transform([idx])[0]
                confidence = float(probabilities[idx])
                results.append({
                    'role': role,
                    'confidence': round(confidence * 100, 1)
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error predicting roles: {str(e)}")
            return self.fallback_prediction(resume_text)
    
    def fallback_prediction(self, resume_text):
        """Fallback prediction based on keywords"""
        text_lower = resume_text.lower()
        
        # Define keyword mappings
        keyword_mapping = {
            'Data Science': ['python', 'machine learning', 'data science', 'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch'],
            'Python Developer': ['python', 'django', 'flask', 'fastapi', 'rest api', 'sql', 'postgresql'],
            'Web Designing': ['html', 'css', 'javascript', 'react', 'angular', 'vue', 'bootstrap', 'ui/ux'],
            'DevOps Engineer': ['docker', 'kubernetes', 'aws', 'azure', 'jenkins', 'ci/cd', 'terraform', 'ansible'],
            'Data Analytics': ['sql', 'excel', 'tableau', 'power bi', 'analytics', 'statistics', 'visualization'],
            'HR': ['human resources', 'recruitment', 'hiring', 'employee relations', 'hr policies'],
            'Operations': ['operations', 'project management', 'process improvement', 'supply chain'],
            'ETL Developer': ['etl', 'data warehouse', 'sql server', 'oracle', 'data integration'],
            'Hadoop': ['hadoop', 'spark', 'hive', 'hbase', 'big data', 'mapreduce'],
            'Blockchain': ['blockchain', 'solidity', 'ethereum', 'smart contracts', 'cryptocurrency']
        }
        
        scores = {}
        for role, keywords in keyword_mapping.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                scores[role] = score
        
        # Sort by score and return top 3
        sorted_roles = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3]
        
        results = []
        for role, score in sorted_roles:
            confidence = min(score * 20 + 30, 95)  # Convert score to percentage
            results.append({
                'role': role,
                'confidence': confidence
            })
        
        # If no matches found, return default roles
        if not results:
            results = [
                {'role': 'General Professional', 'confidence': 75.0},
                {'role': 'Software Developer', 'confidence': 60.0},
                {'role': 'Business Analyst', 'confidence': 45.0}
            ]
        
        return results

class BioGenerator:
    def __init__(self):
        self.bio_templates = self.load_bio_templates()
        logger.info("Bio generator initialized with templates")
    
    def load_bio_templates(self):
        """Load bio generation templates"""
        return {
            'Data Science': [
                "Passionate {role} with expertise in {skills}. Dedicated to transforming data into actionable insights that drive business growth and innovation.",
                "Experienced {role} specializing in {skills}. Committed to building intelligent systems that solve complex business challenges through data-driven approaches.",
                "Results-driven {role} with strong background in {skills}. Focused on leveraging advanced analytics to create meaningful impact in organizations."
            ],
            'Python Developer': [
                "Experienced {role} specializing in {skills}. Committed to building scalable solutions and clean, efficient code that delivers exceptional user experiences.",
                "Passionate {role} with expertise in {skills}. Dedicated to creating robust applications and contributing to open-source projects that make a difference.",
                "Skilled {role} with strong background in {skills}. Focused on writing maintainable code and implementing best practices in software development."
            ],
            'Web Designing': [
                "Creative {role} with a passion for {skills}. Focused on creating intuitive and visually appealing digital experiences that engage users.",
                "Experienced {role} specializing in {skills}. Committed to designing user-centered solutions that combine aesthetics with functionality.",
                "Innovative {role} with expertise in {skills}. Dedicated to crafting beautiful, responsive designs that enhance user interaction and satisfaction."
            ],
            'DevOps Engineer': [
                "Results-driven {role} with expertise in {skills}. Passionate about streamlining development workflows and ensuring reliable, scalable infrastructure.",
                "Experienced {role} specializing in {skills}. Committed to automating processes and building robust CI/CD pipelines that accelerate software delivery.",
                "Skilled {role} with strong background in {skills}. Focused on optimizing system performance and implementing best practices in cloud infrastructure."
            ],
            'Data Analytics': [
                "Analytical {role} skilled in {skills}. Committed to turning complex data into clear, actionable business insights that drive strategic decisions.",
                "Experienced {role} with expertise in {skills}. Dedicated to uncovering patterns in data that help organizations make informed, data-driven choices.",
                "Results-oriented {role} specializing in {skills}. Focused on creating compelling visualizations and reports that communicate insights effectively."
            ],
            'HR': [
                "People-focused {role} with expertise in {skills}. Committed to fostering positive workplace cultures and supporting employee growth and development.",
                "Experienced {role} specializing in {skills}. Dedicated to building strong teams and creating inclusive environments where everyone can thrive.",
                "Strategic {role} with strong background in {skills}. Focused on aligning human resources with organizational goals and driving talent success."
            ],
            'Operations': [
                "Operations-focused {role} with expertise in {skills}. Committed to optimizing processes and improving efficiency across organizational functions.",
                "Experienced {role} specializing in {skills}. Dedicated to streamlining operations and implementing solutions that enhance productivity and quality.",
                "Results-driven {role} with strong background in {skills}. Focused on process improvement and operational excellence in dynamic business environments."
            ],
            'ETL Developer': [
                "Data integration specialist with expertise in {skills}. Committed to building reliable data pipelines that enable organizations to make informed decisions.",
                "Experienced {role} specializing in {skills}. Dedicated to designing and implementing efficient ETL processes that ensure data quality and accessibility.",
                "Skilled {role} with strong background in {skills}. Focused on creating scalable data solutions that support business intelligence and analytics initiatives."
            ],
            'Hadoop': [
                "Big data specialist with expertise in {skills}. Committed to processing and analyzing large-scale datasets to extract valuable business insights.",
                "Experienced {role} specializing in {skills}. Dedicated to building distributed systems that handle massive data volumes efficiently and reliably.",
                "Skilled {role} with strong background in {skills}. Focused on implementing Hadoop ecosystems that enable organizations to leverage big data effectively."
            ],
            'Blockchain': [
                "Blockchain technology expert with expertise in {skills}. Committed to developing decentralized solutions that transform traditional business models.",
                "Experienced {role} specializing in {skills}. Dedicated to building secure, transparent systems that leverage the power of distributed ledger technology.",
                "Innovative {role} with strong background in {skills}. Focused on creating blockchain applications that solve real-world problems and drive digital transformation."
            ]
        }
    
    def extract_skills(self, text):
        """Extract key skills from resume text"""
        # Common technical skills
        technical_skills = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes',
            'machine learning', 'deep learning', 'tensorflow', 'pytorch',
            'data science', 'analytics', 'tableau', 'power bi',
            'git', 'jenkins', 'ci/cd', 'terraform', 'ansible'
        ]
        
        text_lower = text.lower()
        found_skills = [skill for skill in technical_skills if skill in text_lower]
        
        # Limit to top 5 skills
        return found_skills[:5]
    
    def generate_bio(self, resume_text, role):
        """Generate a professional bio"""
        try:
            # Extract skills
            skills = self.extract_skills(resume_text)
            skills_text = ', '.join(skills[:3]) if skills else 'various technologies'
            
            # Get templates for the role
            role_templates = self.bio_templates.get(role, self.bio_templates.get('Data Science', []))
            
            if role_templates:
                # Select a random template
                template = random.choice(role_templates)
                bio = template.format(role=role, skills=skills_text)
            else:
                # Fallback to generic template
                bio = f"Experienced {role} with expertise in {skills_text}. Dedicated to delivering high-quality solutions and driving innovation in the field."
            
            return bio
            
        except Exception as e:
            logger.error(f"Error generating bio: {str(e)}")
            return self.fallback_bio_generation(resume_text, role)
    
    def fallback_bio_generation(self, resume_text, role):
        """Fallback bio generation using templates"""
        skills = self.extract_skills(resume_text)
        
        # Bio templates based on role
        templates = {
            'Data Science': f"Passionate {role} with expertise in {', '.join(skills[:3]) if skills else 'machine learning and analytics'}. Dedicated to transforming data into actionable insights that drive business growth.",
            'Python Developer': f"Experienced {role} specializing in {', '.join(skills[:3]) if skills else 'Python development'}. Committed to building scalable solutions and clean, efficient code.",
            'Web Designing': f"Creative {role} with a passion for {', '.join(skills[:3]) if skills else 'user experience design'}. Focused on creating intuitive and visually appealing digital experiences.",
            'DevOps Engineer': f"Results-driven {role} with expertise in {', '.join(skills[:3]) if skills else 'cloud infrastructure and automation'}. Passionate about streamlining development workflows.",
            'Data Analytics': f"Analytical {role} skilled in {', '.join(skills[:3]) if skills else 'data analysis and visualization'}. Committed to turning complex data into clear, actionable business insights."
        }
        
        # Default template
        default_template = f"Experienced {role} with expertise in {', '.join(skills[:3]) if skills else 'various technologies'}. Dedicated to delivering high-quality solutions and driving innovation in the field."
        
        return templates.get(role, default_template)
