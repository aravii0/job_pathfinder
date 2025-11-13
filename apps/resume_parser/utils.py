import os
import re
import spacy
from PyPDF2 import PdfReader
from docx import Document
from .models import ExtractedSkill
from django.utils import timezone

# Load spaCy transformer model
nlp = spacy.load("en_core_web_trf")

# Curated skill keywords
SKILL_KEYWORDS = ['Python', 'Django', 'JavaScript', 'React', 'AWS', 'SQL', 'Linux', 'Docker']


class ResumeParser:
    def extract_text_from_pdf(self, file_path):
        text = ''
        with open(file_path, 'rb') as f:
            reader = PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text() or ''
                text += page_text + '\n'
        return text

    def extract_text_from_docx(self, file_path):
        doc = Document(file_path)
        full_text = [para.text for para in doc.paragraphs]
        return '\n'.join(full_text)

    def extract_email(self, text):
        pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        match = re.search(pattern, text)
        return match.group(0) if match else ''

    def extract_phone(self, text):
        pattern = r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3,4}\)?[-.\s]?)?[\d\s-]{6,10}'
        match = re.search(pattern, text)
        return match.group(0).strip() if match else ''

    def extract_skills(self, text):
        found_skills = []
        text_lower = text.lower()
        for skill in SKILL_KEYWORDS:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        return found_skills

    def extract_name(self, text):
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ == 'PERSON':
                return ent.text
        for line in text.split('\n'):
            if line.strip():
                return line.strip()
        return ''

    def extract_experience(self, text):
        pattern = r'(\d+)\s?\+?\s?(years|yrs|year)'
        match = re.search(pattern, text, re.I)
        return int(match.group(1)) if match else None

    def extract_education(self, text):
        keywords = ['bachelor', 'master', 'b\.tech', 'm\.tech', 'phd', 'degree', 'university', 'college']
        sentences = text.split('.')
        edu_info = [s.strip() for s in sentences if any(k in s.lower() for k in keywords)]
        return ' '.join(edu_info)

    def extract_location(self, text):
        """ Extracts city/state/country from resume text """
        # Check for pin/marker symbol 📍
        if "📍" in text:
            loc_line = [line for line in text.split("\n") if "📍" in line]
            if loc_line:
                return loc_line[0].replace("📍", "").strip()

        # Use spaCy NER for GPE (Geo-Political Entities)
        doc = nlp(text)
        locations = [ent.text for ent in doc.ents if ent.label_ == "GPE"]

        if locations:
            return ", ".join(set(locations[:3]))  # return top 3 unique places

        # Fallback regex for common city/state patterns
        city_pattern = r'(Chennai|Bangalore|Bengaluru|Hyderabad|Mumbai|Delhi|Kolkata|Pune|Coimbatore|Tamil Nadu|Karnataka|India)'
        match = re.search(city_pattern, text, re.I)
        return match.group(0) if match else ''

    def parse_resume(self, resume_obj):
        try:
            file_path = resume_obj.file.path
            if not os.path.exists(file_path):
                print(f'File does not exist: {file_path}')
                return False
            if not os.access(file_path, os.R_OK):
                print(f'File is not readable: {file_path}')
                return False

            if resume_obj.filename.lower().endswith('.pdf'):
                text = self.extract_text_from_pdf(file_path)
            elif resume_obj.filename.lower().endswith(('.docx', '.doc')):
                text = self.extract_text_from_docx(file_path)
            else:
                print(f'Unsupported file type: {resume_obj.filename}')
                return False

            # Extract details
            resume_obj.name = self.extract_name(text)
            resume_obj.email = self.extract_email(text)
            resume_obj.phone = self.extract_phone(text)
            resume_obj.total_experience = self.extract_experience(text) or 0
            resume_obj.education = self.extract_education(text)
            resume_obj.location = self.extract_location(text)  # NEW FIELD
            resume_obj.summary = text[:500] + '...' if len(text) > 500 else text

            resume_obj.is_processed = True
            resume_obj.processed_at = timezone.now()
            resume_obj.save()

            # Clear existing skills
            resume_obj.extracted_skills.all().delete()

            # Extract and save skills
            skills = self.extract_skills(text)
            for skill_name in skills:
                ExtractedSkill.objects.create(
                    resume=resume_obj,
                    skill_name=skill_name,
                    confidence_score=1.0,
                )
            return True

        except Exception as e:
            import traceback
            print(f'Error parsing resume: {e}')
            traceback.print_exc()
            return False
