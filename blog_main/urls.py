"""
URL configuration for blog_main project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path
from core import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.landing, name='landing'),
    path('dashboard/', views.home, name='home'),

    path('addTask/', views.addTask, name='addTask'),
    path('delete_task/<int:id>/', views.delete_Task, name='delete_task'),
    path('mark_as_done/<int:id>/', views.mark_as_done, name='mark_as_done'),
    path('mark_as_undo/<int:id>/', views.mark_as_undone, name='mark_as_undone'),
    path('edit_task/<int:id>/', views.edit_task, name='edit_task'),

    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('signup/', views.signup, name='signup'),
  
path("ai-breakdown/", views.ai_breakdown, name="ai_breakdown"),
path("ai-history/", views.ai_history, name="ai_history"),
path("approve-ai/<int:id>/", views.approve_ai, name="approve_ai"),
path("reject-ai/<int:id>/", views.reject_ai, name="reject_ai"),
]