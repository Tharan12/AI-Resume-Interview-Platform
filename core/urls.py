from django.contrib import admin
from django.urls import path
from career import views
urlpatterns = [
 path('admin/', admin.site.urls), path('', views.home, name='home'), path('dashboard/', views.dashboard, name='dashboard'),
 path('register/', views.register, name='register'), path('login/', views.login_view, name='login'), path('logout/', views.logout_view, name='logout'),
 path('ats/', views.ats_page, name='ats'), path('api/ats/analyze/', views.ats_analyze, name='ats_analyze'),
 path('interview/', views.interview_page, name='interview'), path('api/interview/evaluate/', views.evaluate_answer, name='evaluate_answer'),
]
