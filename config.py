"""
LinkedMind Configuration
Configuration settings for the LinkedMind application
"""

import os

class Config:
    """Base configuration"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'linkedmind_secret_key_2024'
    DEBUG = True
    
    # File upload settings
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'pdf', 'txt'}
    
    # ML Model settings
    MODEL_FILES = {
        'resume_model': 'resume_model.pkl',
        'vectorizer': 'resume_vectorizer.pkl',
        'encoder': 'resume_encoder.pkl'
    }
    
    # Bio generation settings
    BIO_GENERATION = {
        'model_name': 'distilgpt2',
        'max_length': 100,
        'temperature': 0.7,
        'do_sample': True
    }
    
    # Resume analysis settings
    RESUME_ANALYSIS = {
        'max_features': 5000,
        'ngram_range': (1, 2),
        'max_iter': 1000,
        'random_state': 42
    }
    
    # UI settings
    UI = {
        'primary_color': '#0077b5',
        'secondary_color': '#00a0dc',
        'success_color': '#28a745',
        'error_color': '#dc3545',
        'warning_color': '#ffc107'
    }
    
    # Job categories (fallback if model not available)
    JOB_CATEGORIES = [
        'Data Science',
        'Python Developer', 
        'Web Designing',
        'HR',
        'Hadoop',
        'Blockchain',
        'ETL Developer',
        'Operations',
        'Data Analytics',
        'DevOps Engineer'
    ]

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    SECRET_KEY = 'testing-secret-key'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
