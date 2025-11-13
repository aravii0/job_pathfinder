from celery import shared_task
from .utils import fetch_adzuna_jobs_for_skills, fetch_jooble_jobs
import logging

logger = logging.getLogger(__name__)

@shared_task
def fetch_all_jobs():
    logger.info("Starting daily job fetch.")
    skills = ["Python", "Django", "React", "SQL", "AWS"]
    total_adzuna = fetch_adzuna_jobs_for_skills(skills, location="India")
    total_jooble = fetch_jooble_jobs(skills, location="India")
    logger.info(f"Fetch complete: Adzuna={total_adzuna}, Jooble={total_jooble}")
