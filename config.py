"""
Configuration settings for Job Assistant Application
"""
import os
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).parent

# Data directories
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
TEMPLATES_DIR = BASE_DIR / "templates"
LOGS_DIR = BASE_DIR / "logs"

# Ensure directories exist
for directory in [RAW_DATA_DIR, PROCESSED_DATA_DIR, TEMPLATES_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Scraping settings
SCRAPING_CONFIG = {
    "headless": True,
    "wait_time": 3,
    "scroll_pause": 2,
    "max_retries": 3,
    "jobs_per_search": 50,
    "delay_between_searches": 10
}

# AI Model settings
AI_CONFIG = {
    "model_name": "distilgpt2",
    "max_length": 200,
    "temperature": 0.7,
    "cache_dir": BASE_DIR / "transformers_cache"
}

# Skills taxonomy (common tech skills)
SKILLS_TAXONOMY = [
    # Programming Languages
    "Python", "Java", "JavaScript", "TypeScript", "R", "SQL",
    "C++", "C#", "Go", "Rust", "Ruby", "PHP", "Swift", "Kotlin",
    
    # Data Analysis & Science
    "Pandas", "NumPy", "SciPy", "Statistical Analysis", 
    "Data Cleaning", "Data Wrangling", "ETL",
    
    # Visualization
    "Tableau", "Power BI", "Matplotlib", "Seaborn", "Plotly",
    "Excel", "Google Analytics", "Looker", "D3.js",
    
    # Machine Learning
    "Machine Learning", "Deep Learning", "Scikit-learn",
    "TensorFlow", "PyTorch", "Keras", "XGBoost",
    "Neural Networks", "NLP", "Computer Vision",
    
    # Big Data
    "Spark", "Hadoop", "Kafka", "Airflow", "Hive", "Pig",
    
    # Databases
    "MySQL", "PostgreSQL", "MongoDB", "Redis", "Cassandra",
    "Oracle", "SQL Server", "DynamoDB",
    
    # Cloud & Tools
    "AWS", "Azure", "GCP", "Docker", "Kubernetes",
    "Git", "Jenkins", "CircleCI", "Terraform",
    
    # Web & APIs
    "REST API", "FastAPI", "Django", "Flask", "Node.js",
    "React", "Vue.js", "Angular",
    
    # Analytics & Business
    "A/B Testing", "Business Intelligence", "KPI Tracking",
    "Agile", "Scrum", "JIRA", "Customer Segmentation",
    "Predictive Modeling", "Time Series Analysis"
]

# Job search locations (Indian cities)
LOCATIONS = [
    "Bangalore", "Mumbai", "Hyderabad", "Pune", "Delhi",
    "Chennai", "Kolkata", "Gurgaon", "Noida"
]

# Job titles to search
JOB_TITLES = [
    "Data Analyst", "Data Scientist", "Business Analyst",
    "Business Intelligence Analyst", "Machine Learning Engineer",
    "Data Engineer", "Analytics Engineer", "Product Analyst"
]

# Database settings
DATABASE_CONFIG = {
    "db_path": DATA_DIR / "applications.db",
    "backup_enabled": True
}

# Application settings
APP_CONFIG = {
    "app_name": "AI Job Application Assistant",
    "version": "1.0.0",
    "author": "Priyanka Malavade",
    "page_icon": "🤖"
}