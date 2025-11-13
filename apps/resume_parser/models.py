from django.db import models
from django.contrib.auth.models import User

def resume_upload_path(instance, filename):
    return f'resumes/{instance.user.username}/{filename}'

class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    file = models.FileField(upload_to=resume_upload_path)
    filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    is_processed = models.BooleanField(default=False)
    
    # Extracted Information
    name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=100, blank=True)
    total_experience = models.FloatField(null=True, blank=True)
    education = models.TextField(blank=True)
    summary = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.filename}"

class ExtractedSkill(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='extracted_skills')
    skill_name = models.CharField(max_length=100)
    skill_category = models.CharField(max_length=50, blank=True)
    confidence_score = models.FloatField(default=0.0)
    
    class Meta:
        unique_together = ['resume', 'skill_name']
        
    def __str__(self):
        return f"{self.resume.user.username} - {self.skill_name}"

class Experience(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='experiences')
    company_name = models.CharField(max_length=200)
    position = models.CharField(max_length=200)
    start_date = models.CharField(max_length=50, blank=True)
    end_date = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.company_name} - {self.position}"

class Education(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='educations')
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=200)
    field_of_study = models.CharField(max_length=200, blank=True)
    graduation_year = models.CharField(max_length=10, blank=True)
    
    def __str__(self):
        return f"{self.institution} - {self.degree}"
