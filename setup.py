#!/usr/bin/env python3
"""
LinkedMind Setup Script
This script sets up the LinkedMind application and trains the initial model
"""

import os
import sys
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import joblib
import nltk
import re
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

def download_nltk_data():
    """Download required NLTK data"""
    print("📚 Downloading NLTK data...")
    try:
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        print("✅ NLTK data downloaded successfully!")
        return True
    except Exception as e:
        print(f"❌ Error downloading NLTK data: {e}")
        return False

def preprocess_text(text):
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

def train_initial_model():
    """Train the initial resume classification model"""
    print("🤖 Training initial ML model...")
    
    try:
        # Check if dataset exists
        if not os.path.exists('UpdatedResumeDataSet.csv'):
            print("❌ Dataset file not found!")
            return False
        
        # Load the dataset
        print("📊 Loading dataset...")
        df = pd.read_csv('UpdatedResumeDataSet.csv')
        
        # Clean the data
        print("🧹 Cleaning data...")
        df = df.dropna()
        df['Resume'] = df['Resume'].apply(preprocess_text)
        
        # Get unique categories
        categories = df['Category'].unique().tolist()
        print(f"📋 Found {len(categories)} job categories: {', '.join(categories)}")
        
        # Prepare features and labels
        X = df['Resume']
        y = df['Category']
        
        # Encode labels
        print("🔢 Encoding labels...")
        label_encoder = LabelEncoder()
        y_encoded = label_encoder.fit_transform(y)
        
        # Vectorize text
        print("📝 Vectorizing text...")
        vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
        X_vectorized = vectorizer.fit_transform(X)
        
        # Split data
        print("✂️  Splitting data...")
        X_train, X_test, y_train, y_test = train_test_split(
            X_vectorized, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        
        # Train model
        print("🎯 Training model...")
        model = LogisticRegression(max_iter=1000, random_state=42)
        model.fit(X_train, y_train)
        
        # Calculate accuracy
        accuracy = model.score(X_test, y_test)
        print(f"✅ Model trained with accuracy: {accuracy:.3f}")
        
        # Save model components
        print("💾 Saving model...")
        joblib.dump(model, 'resume_model.pkl')
        joblib.dump(vectorizer, 'resume_vectorizer.pkl')
        joblib.dump(label_encoder, 'resume_encoder.pkl')
        
        print("✅ Model saved successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error training model: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    directories = ['uploads', 'backend']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"📁 Created directory: {directory}")

def main():
    """Main setup function"""
    print("🧠 LinkedMind Setup")
    print("=" * 30)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required!")
        sys.exit(1)
    
    print(f"✅ Python version: {sys.version.split()[0]}")
    
    # Create directories
    create_directories()
    
    # Download NLTK data
    if not download_nltk_data():
        print("⚠️  Continuing without NLTK data...")
    
    # Train initial model
    if train_initial_model():
        print("\n🎉 Setup completed successfully!")
        print("You can now run the application with: python run.py")
    else:
        print("\n⚠️  Setup completed with warnings.")
        print("The app will use fallback methods for predictions.")
        print("You can still run the application with: python run.py")

if __name__ == "__main__":
    main()
