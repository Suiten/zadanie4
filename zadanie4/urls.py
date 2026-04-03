"""
URL configuration for zadanie4 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Store app URLs (including custom admin-like views) should come first
    # if they might use prefixes that could conflict with the main admin.
    path('', include('store.urls')), 
    path('admin/', admin.site.urls), # Django's main admin site
    path('accounts/', include('django.contrib.auth.urls')), # For login, logout, password reset etc.
    # We will add store app URLs later, for example:
    # path('store/', include('store.urls')),
]
