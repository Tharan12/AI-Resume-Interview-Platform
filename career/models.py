from django.db import models
from django.contrib.auth.models import User
class ResumeAnalysis(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='resume_analyses')
    file_name=models.CharField(max_length=255)
    role=models.CharField(max_length=160,blank=True)
    score=models.PositiveSmallIntegerField()
    matched=models.JSONField(default=list)
    missing=models.JSONField(default=list)
    suggestions=models.JSONField(default=list)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'{self.user.username} · {self.score}% · {self.file_name}'
class InterviewResult(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='interview_results')
    role=models.CharField(max_length=160)
    question=models.TextField()
    answer=models.TextField()
    score=models.PositiveSmallIntegerField()
    feedback=models.JSONField(default=list)
    created_at=models.DateTimeField(auto_now_add=True)
