# AI Job Pathfinder - Smart Career Assistant

A comprehensive Django-based career assistance platform that helps job seekers find perfect opportunities through AI-powered resume parsing, job matching, and skill gap analysis.

## Features

- **Resume Parsing**: AI-powered extraction of skills from PDF/DOCX files
- **Job Matching**: Smart recommendations from Indeed, Naukri, LinkedIn  
- **Skill Gap Analysis**: Identifies missing skills for target roles
- **Course Recommendations**: Personalized learning from Udemy, Coursera, edX
- **Career Reports**: Professional PDF reports with insights
- **User Dashboard**: Comprehensive career management interface

## Quick Start

### 1. Setup Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt

# Download spaCy model for NLP
python -m spacy download en_core_web_sm
```

### 2. Database Setup
```bash
# Create database tables
python manage.py migrate

# Setup demo data (jobs, courses, demo user)
python manage.py setup_demo_data

# Create admin superuser
python manage.py createsuperuser
```

### 3. Run Application
```bash
# Start development server
python manage.py runserver

# Access application at: http://127.0.0.1:8000/
```

### 4. Demo Access
- **Demo User**: username=demo, password=demo123
- **Admin Panel**: http://127.0.0.1:8000/admin/

## Project Structure

```
ai_job_pathfinder/
├── manage.py                      # Django management script
├── requirements.txt               # Python dependencies
├── README.md                      # This file
├── ai_job_pathfinder/            # Main project settings
├── apps/                         # Django applications
│   ├── core/                     # User auth & profiles
│   ├── resume_parser/            # Resume processing
│   ├── job_matcher/              # Job search & matching
│   ├── course_recommender/       # Course suggestions
│   └── report_generator/         # PDF report generation
├── templates/                    # HTML templates
├── static/                      # CSS, JS, images
└── media/                       # User uploads (created at runtime)
```

## Technologies Used

- **Backend**: Django 4.2, Python 3.8+, SQLite
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **NLP**: spaCy, NLTK for resume parsing
- **PDF**: ReportLab for report generation, PyPDF2 for parsing
- **APIs**: Demo data for Indeed, Naukri, LinkedIn, Udemy, Coursera

## Key Components

### Resume Parser
- Supports PDF and DOCX file uploads
- Extracts skills, experience, contact information
- Uses spaCy NLP for intelligent text processing
- Provides confidence scores for extracted skills

### Job Matcher  
- Scrapes jobs from multiple platforms (demo data)
- Calculates match scores based on user skills
- Provides direct application links
- Tracks application status

### Course Recommender
- Identifies skill gaps from job requirements
- Recommends courses from top platforms
- Creates personalized learning paths
- Tracks course progress

### Report Generator
- Creates professional PDF career reports
- Multiple report types available
- Includes charts, tables, and insights
- Secure download management

## License

MIT License - Feel free to use for personal and commercial projects.

## Support

For issues or questions, please check the Django documentation or create an issue in the project repository.
