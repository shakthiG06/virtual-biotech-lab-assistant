"""
URL configuration for BioMentor project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('learning/', include('learning.urls')),
    path('assessments/', include('assessments.urls')),
    path('analytics/', include('analytics.urls')),
    path('api/', include('ai_engine.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
