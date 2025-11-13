from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Resume, ExtractedSkill, Experience, Education
from .forms import ResumeUploadForm
from .utils import ResumeParser
import os

@login_required
def upload_resume(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.filename = resume.file.name
            resume.save()

            # Process resume
            try:
                parser = ResumeParser()
                success = parser.parse_resume(resume)
                if success:
                    messages.success(request, 'Resume uploaded and processed successfully!')
                    return redirect('resume_detail', pk=resume.pk)
                else:
                    messages.warning(request, 'Resume uploaded but processing failed. Please try again.')
            except Exception as e:
                messages.error(request, f'Error processing resume: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ResumeUploadForm()

    return render(request, 'resume_parser/upload.html', {'form': form})

@login_required
def resume_list(request):
    resumes = Resume.objects.filter(user=request.user)
    return render(request, 'resume_parser/list.html', {'resumes': resumes})

@login_required
def resume_detail(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    skills = ExtractedSkill.objects.filter(resume=resume).order_by('-confidence_score')
    experiences = Experience.objects.filter(resume=resume)
    educations = Education.objects.filter(resume=resume)

    context = {
        'resume': resume,
        'skills': skills,
        'experiences': experiences,
        'educations': educations,
    }
    return render(request, 'resume_parser/detail.html', context)

@login_required
def delete_resume(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    if request.method == 'POST':
        # Delete file from filesystem
        if resume.file and os.path.exists(resume.file.path):
            os.remove(resume.file.path)
        resume.delete()
        messages.success(request, 'Resume deleted successfully!')
        return redirect('resume_list')

    return render(request, 'resume_parser/delete_confirm.html', {'resume': resume})
