"""Minimal keyword-based analyzer; no heavy deps"""
import re
import nltk
from nltk.corpus import stopwords  # kept for availability; not strictly required
from nltk.tokenize import word_tokenize  # kept for availability; not strictly required
import os
import logging
import random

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
        self.job_categories = [
            'Data Science', 'Python Developer', 'Web Designing', 
            'HR', 'Hadoop', 'Blockchain', 'ETL Developer', 
            'Operations', 'Data Analytics', 'DevOps Engineer'
        ]
        logger.info("Resume analyzer initialized with keyword-based system")
    
    def preprocess_text(self, text):
        """Clean and preprocess text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def predict_roles(self, resume_text):
        """Predict job roles for a resume using keyword matching"""
        try:
            # Preprocess text
            processed_text = self.preprocess_text(resume_text)
            
            # Define keyword mappings
            keyword_mapping = {
                'Data Science': ['python', 'machine learning', 'data science', 'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'analytics', 'statistics'],
                'Python Developer': ['python', 'django', 'flask', 'fastapi', 'rest api', 'sql', 'postgresql', 'mysql', 'mongodb'],
                'Web Designing': ['html', 'css', 'javascript', 'react', 'angular', 'vue', 'bootstrap', 'ui/ux', 'frontend', 'design'],
                'DevOps Engineer': ['docker', 'kubernetes', 'aws', 'azure', 'jenkins', 'ci/cd', 'terraform', 'ansible', 'cloud', 'deployment'],
                'Data Analytics': ['sql', 'excel', 'tableau', 'power bi', 'analytics', 'statistics', 'visualization', 'reporting'],
                'HR': ['human resources', 'recruitment', 'hiring', 'employee relations', 'hr policies', 'talent acquisition'],
                'Operations': ['operations', 'project management', 'process improvement', 'supply chain', 'logistics'],
                'ETL Developer': ['etl', 'data warehouse', 'sql server', 'oracle', 'data integration', 'data pipeline'],
                'Hadoop': ['hadoop', 'spark', 'hive', 'hbase', 'big data', 'mapreduce', 'cloudera'],
                'Blockchain': ['blockchain', 'solidity', 'ethereum', 'smart contracts', 'cryptocurrency', 'defi']
            }
            
            scores = {}
            for role, keywords in keyword_mapping.items():
                score = 0
                for keyword in keywords:
                    if keyword in processed_text:
                        score += 1
                if score > 0:
                    scores[role] = score
            
            # Sort by score and return top 3
            sorted_roles = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3]
            
            results = []
            for role, score in sorted_roles:
                # Convert score to confidence percentage
                confidence = min(score * 15 + 40, 95)  # Scale score to 40-95%
                results.append({
                    'role': role,
                    'confidence': round(confidence, 1)
                })
            
            # If no matches found, return default roles
            if not results:
                results = [
                    {'role': 'General Professional', 'confidence': 75.0},
                    {'role': 'Software Developer', 'confidence': 60.0},
                    {'role': 'Business Analyst', 'confidence': 45.0}
                ]
            
            return results
            
        except Exception as e:
            logger.error(f"Error predicting roles: {str(e)}")
            return [
                {'role': 'General Professional', 'confidence': 75.0},
                {'role': 'Software Developer', 'confidence': 60.0},
                {'role': 'Business Analyst', 'confidence': 45.0}
            ]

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
            return f"Experienced {role} with expertise in various technologies. Dedicated to delivering high-quality solutions and driving innovation in the field."
