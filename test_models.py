#!/usr/bin/env python3
"""
LinkedMind Model Test Script
Test the ML models to ensure they work correctly
"""

import sys
import os
sys.path.append('backend')

from model_utils import ResumeAnalyzer, BioGenerator

def test_resume_analyzer():
    """Test the resume analyzer"""
    print("🧪 Testing Resume Analyzer...")
    
    try:
        analyzer = ResumeAnalyzer()
        
        # Test resume text
        test_resume = """
        John Doe
        Data Scientist
        
        Skills:
        - Python (pandas, numpy, scikit-learn, tensorflow)
        - Machine Learning (regression, classification, clustering)
        - Data Visualization (matplotlib, seaborn, plotly)
        - SQL and Database Management
        - Statistical Analysis
        
        Experience:
        - 3 years as Data Scientist at TechCorp
        - Built predictive models for customer churn
        - Implemented machine learning pipelines
        - Created data visualizations and dashboards
        
        Education:
        - MS in Data Science from University of Technology
        - BS in Computer Science
        """
        
        print("📝 Analyzing test resume...")
        predictions = analyzer.predict_roles(test_resume)
        
        print("✅ Resume analysis successful!")
        print("📊 Predictions:")
        for i, pred in enumerate(predictions, 1):
            print(f"  {i}. {pred['role']}: {pred['confidence']}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Resume analyzer test failed: {e}")
        return False

def test_bio_generator():
    """Test the bio generator"""
    print("\n🧪 Testing Bio Generator...")
    
    try:
        generator = BioGenerator()
        
        # Test bio generation
        test_skills = "Python, Machine Learning, Data Science, SQL, TensorFlow"
        test_role = "Data Scientist"
        
        print("✨ Generating test bio...")
        bio = generator.generate_bio(test_skills, test_role)
        
        print("✅ Bio generation successful!")
        print(f"📝 Generated bio: {bio}")
        
        return True
        
    except Exception as e:
        print(f"❌ Bio generator test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🧠 LinkedMind Model Tests")
    print("=" * 30)
    
    # Test resume analyzer
    analyzer_success = test_resume_analyzer()
    
    # Test bio generator
    bio_success = test_bio_generator()
    
    # Summary
    print("\n📋 Test Summary:")
    print(f"  Resume Analyzer: {'✅ PASS' if analyzer_success else '❌ FAIL'}")
    print(f"  Bio Generator: {'✅ PASS' if bio_success else '❌ FAIL'}")
    
    if analyzer_success and bio_success:
        print("\n🎉 All tests passed! Models are working correctly.")
        return True
    else:
        print("\n⚠️  Some tests failed. Check the error messages above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
