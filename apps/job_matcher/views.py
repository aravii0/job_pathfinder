from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.utils import timezone
from django.core.cache import cache
from apps.resume_parser.models import Resume
from .models import JobMatch
from .utils import fetch_adzuna_jobs_for_skills, fetch_jooble_jobs, match_jobs_for_user
import logging

logger = logging.getLogger(__name__)


@login_required
def recommended_jobs(request):
    user = request.user
    resumes = Resume.objects.filter(user=user, is_processed=True)

    if not resumes.exists():
        return render(request, 'job_matcher/recommendations.html', {
            'message': 'Please upload and process a resume to get job recommendations.',
            'job_matches': [],
        })

    # Collect all user skills
    skills = set()
    for resume in resumes:
        skills.update(skill.skill_name for skill in resume.extracted_skills.all())

    if not skills:
        return render(request, 'job_matcher/recommendations.html', {
            'message': 'No skills extracted yet. Please upload a clear resume.',
            'job_matches': [],
        })

    # ✅ Check if we fetched recently (cache prevents re-fetch for 6 hours)
    cache_key = f"job_refresh_time_{user.id}"
    last_refresh = cache.get(cache_key)
    six_hours_ago = timezone.now() - timezone.timedelta(hours=6)

    if not last_refresh or last_refresh < six_hours_ago:
        logger.info(f"[JobMatcher] Fetching fresh jobs for {user.username}")
        try:
            fetch_adzuna_jobs_for_skills(skills)
            fetch_jooble_jobs(skills)
            match_jobs_for_user(skills, user)
            cache.set(cache_key, timezone.now(), timeout=6 * 60 * 60)  # 6 hours cache
        except Exception as e:
            logger.error(f"[JobMatcher] Error while fetching jobs for {user.username}: {e}")

    else:
        logger.info(f"[JobMatcher] Using cached jobs for {user.username}")

    # ✅ Filter matching jobs
    query = Q()
    for skill in skills:
        query |= Q(job__requirements__icontains=skill)

    job_matches = (
        JobMatch.objects.filter(user=user)
        .filter(query)
        .order_by("-match_score")[:30]
    )

    message = (
        "Showing cached job matches (updated within last 6 hours)."
        if last_refresh and last_refresh > six_hours_ago
        else "Fetching latest jobs... please wait a few seconds."
    )

    return render(request, 'job_matcher/recommendations.html', {
        'job_matches': job_matches,
        'skills': skills,
        'message': message,
    })
