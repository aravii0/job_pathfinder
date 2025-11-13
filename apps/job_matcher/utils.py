import requests
import time
import logging
import spacy
from datetime import datetime, timedelta
from django.utils import timezone
from django.conf import settings
from django.db import transaction
from .models import Job

# Load language model once
nlp = spacy.load("en_core_web_sm")
logger = logging.getLogger(__name__)

# ---------- Safe Request Wrapper ----------
def safe_request(method, url, retries=3, **kwargs):
    """Handles API requests with retry + error logging"""
    for attempt in range(retries):
        try:
            resp = requests.request(method, url, timeout=10, **kwargs)
            if resp.status_code == 200:
                return resp
            logger.warning(f"API failed [{resp.status_code}] {url}")
        except Exception as e:
            logger.error(f"Request error: {e}")
        time.sleep(2 ** attempt)
    return None


# ---------- Skill Extraction ----------
def extract_skills_from_text(text):
    doc = nlp(text or "")
    skills = set()
    for ent in doc.ents:
        if ent.label_ in ["ORG", "PRODUCT", "NORP", "LANGUAGE"]:
            skills.add(ent.text.lower())
    for chunk in doc.noun_chunks:
        if len(chunk.text) >= 3:
            skills.add(chunk.text.lower())
    return list(skills)


# ---------- Date Validation ----------
def _is_recent(date_str, date_format="%Y-%m-%d"):
    try:
        dt = datetime.strptime(date_str, date_format)
        return dt >= datetime.now() - timedelta(days=10)
    except:
        return False


# ---------- Job Fetcher (Adzuna) ----------
def fetch_adzuna_jobs_for_skills(skill_list, location="India"):
    total = 0
    adzuna_regions = ["in", "gb", "us"]  # Try fallback regions if India is dry

    # Broaden skill coverage with multiple aliases
    skill_aliases = {
    "python": ["python developer", "django", "flask", "backend engineer", "python automation"],
    "java": ["java developer", "spring boot", "backend developer", "software engineer"],
    "javascript": ["frontend developer", "javascript", "react", "angular", "vue", "node.js"],
    "aws": ["aws engineer", "cloud engineer", "devops", "cloud architect", "infrastructure engineer"],
    "sql": ["sql developer", "database developer", "data analyst", "mysql", "postgresql"],
    "data engineering": ["data engineer", "etl engineer", "spark", "airflow", "big data"],
    "machine learning": ["ml engineer", "data scientist", "deep learning engineer"],
    }


    # Build merged query list (prevent duplicates)
    processed_skills = set()

    for skill in skill_list:
        if not skill:
            continue
        skill = skill.lower().strip()
        if skill in processed_skills:
            continue
        processed_skills.add(skill)

        queries = skill_aliases.get(skill, [skill])
        for query in queries:
            for region in adzuna_regions:
                base = f"https://api.adzuna.com/v1/api/jobs/{region}/search/1"
                params = {
                    "app_id": settings.ADZUNA_APP_ID,
                    "app_key": settings.ADZUNA_APP_KEY,
                    "what": query,
                    "where": location,
                    "results_per_page": 25,
                    "sort_by": "date",
                }

                resp = safe_request("GET", base, params=params)
                if not resp:
                    continue

                results = resp.json().get("results", [])
                if not results:
                    continue  # try next region or keyword

                for job in results:
                    created = job.get("created") or job.get("created_date")
                    if not created or not _is_recent(created[:10]):
                        continue

                    title = job.get("title", "N/A")
                    description = job.get("description", "")
                    company_name = job.get("company", {}).get("display_name", "Unknown")
                    location_name = job.get("location", {}).get("display_name", "")
                    posted = datetime.strptime(created[:10], "%Y-%m-%d")
                    link = job.get("redirect_url", "")

                    extracted_skills = set(extract_skills_from_text(description))
                    extracted_skills.add(skill.lower())

                    # Store or update job in DB
                    with transaction.atomic():
                        obj, created_flag = Job.objects.update_or_create(
                            external_id=str(job.get("id", "")),
                            defaults={
                                "title": title,
                                "company": company_name,
                                "location": location_name,
                                "description": description,
                                "requirements": ", ".join(extracted_skills),
                                "apply_link": link,
                                "posted_date": timezone.make_aware(posted),
                                "is_active": True,
                            },
                        )
                        if created_flag:
                            total += 1
                break  # if success in one region, skip to next skill
    logger.info(f"[Adzuna] Added/Updated {total} jobs")
    return total


# ---------- Job Fetcher (Jooble) ----------
def fetch_jooble_jobs(skill_list, location="India"):
    total = 0
    url = f"https://jooble.org/api/{settings.JOOBLE_API_KEY}"
    headers = {"Content-Type": "application/json"}

    for skill in skill_list:
        payload = {"keywords": skill, "location": location, "count": 20}
        resp = safe_request("POST", url, json=payload, headers=headers)
        if not resp:
            continue

        for job in resp.json().get("jobs", []):
            created = job.get("date")
            if not created or not _is_recent(created[:10]):
                continue

            posted = datetime.fromisoformat(created[:10])
            desc = job.get("snippet", "") or job.get("description", "")
            skills = set(extract_skills_from_text(desc))
            skills.add(skill.lower())

            with transaction.atomic():
                obj, created_flag = Job.objects.update_or_create(
                    external_id=str(job.get("id", "")),
                    defaults={
                        "title": job.get("title", "N/A"),
                        "company": job.get("company", "Unknown"),
                        "location": job.get("location", ""),
                        "description": desc,
                        "requirements": ", ".join(skills),
                        "apply_link": job.get("link", ""),
                        "posted_date": timezone.make_aware(posted),
                        "is_active": True,
                    },
                )
                if created_flag:
                    total += 1
    logger.info(f"[Jooble] Added/Updated {total} jobs")
    return total


# ---------- Matching ----------
def match_jobs_for_user(user_skills, user):
    user_skills_set = {s.lower() for s in user_skills if s}
    jobs = Job.objects.filter(is_active=True)

    from .models import JobMatch

    for job in jobs:
        job_skills = {s.strip().lower() for s in job.requirements.split(",") if s.strip()}
        matching_skills = user_skills_set.intersection(job_skills)
        missing_skills = job_skills - user_skills_set

        score = (len(matching_skills) * 0.7) / max(len(job_skills), 1)

        # Slight boost for diverse skills
        if any(k in matching_skills for k in ["aws", "javascript", "react", "devops"]):
            score *= 1.2

        JobMatch.objects.update_or_create(
            user=user,
            job=job,
            defaults={
                "match_score": round(min(score, 1.0), 2),
                "matching_skills": list(matching_skills),
                "missing_skills": list(missing_skills),
            },
        )
    logger.info(f"[Matcher] Job matching complete for {user.username}")
