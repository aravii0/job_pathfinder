from django.contrib import admin
from .models import Resume, ExtractedSkill, Experience, Education

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['user', 'filename', 'uploaded_at', 'is_processed']
    list_filter = ['uploaded_at', 'is_processed']
    search_fields = ['user__username', 'filename', 'name', 'email']
    readonly_fields = ['uploaded_at', 'processed_at']

@admin.register(ExtractedSkill)
class ExtractedSkillAdmin(admin.ModelAdmin):
    list_display = ['resume', 'skill_name', 'skill_category', 'confidence_score']
    list_filter = ['skill_category', 'confidence_score']
    search_fields = ['skill_name', 'resume__user__username']

@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ['resume', 'company_name', 'position', 'start_date', 'end_date']
    search_fields = ['company_name', 'position']

@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ['resume', 'institution', 'degree', 'field_of_study', 'graduation_year']
    search_fields = ['institution', 'degree', 'field_of_study']
