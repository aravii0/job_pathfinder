from django.urls import path
from . import views

urlpatterns = [
    # path('search/', views.job_search, name='job_search'),  # Remove or comment this line
    path('recommendations/', views.recommended_jobs, name='recommended_jobs'),
]
