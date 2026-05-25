from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('allauth.urls')), # Standard django-allauth urls for Google SSO
    path('', include('tracker.urls')),         # Tracker app urls
]
