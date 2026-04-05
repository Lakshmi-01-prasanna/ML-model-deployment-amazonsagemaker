from django.db import models
from django.contrib.auth.models import User


class MLModel(models.Model):
    STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('analyzed', 'Analyzed'),
        ('ready', 'Ready to Deploy'),
        ('deploying', 'Deploying'),
        ('deployed', 'Deployed'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='models')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='models/')
    file_type = models.CharField(max_length=20, blank=True)  # pkl, joblib, h5
    accuracy = models.FloatField(null=True, blank=True)
    precision = models.FloatField(null=True, blank=True)
    recall = models.FloatField(null=True, blank=True)
    f1_score = models.FloatField(null=True, blank=True)
    dataset_info = models.JSONField(null=True, blank=True)
    graph_path = models.CharField(max_length=500, blank=True)
    confusion_matrix_path = models.CharField(max_length=500, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploaded')
    s3_path = models.CharField(max_length=500, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.name} ({self.user.username})"

    def get_file_extension(self):
        import os
        _, ext = os.path.splitext(self.file.name)
        return ext.lower()


class Deployment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('creating', 'Creating'),
        ('active', 'Active'),
        ('failed', 'Failed'),
        ('deleted', 'Deleted'),
    ]

    model = models.ForeignKey(MLModel, on_delete=models.CASCADE, related_name='deployments')
    endpoint_name = models.CharField(max_length=200, unique=True)
    endpoint_url = models.CharField(max_length=500, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    instance_type = models.CharField(max_length=50, default='ml.t2.medium')
    region = models.CharField(max_length=50, default='us-east-1')
    logs = models.TextField(blank=True)
    deployed_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-deployed_at']

    def __str__(self):
        return f"{self.endpoint_name} - {self.status}"


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('upload', 'Model Upload'),
        ('analyze', 'Model Analysis'),
        ('deploy', 'Model Deployment'),
        ('delete', 'Model Deleted'),
        ('login', 'User Login'),
        ('logout', 'User Logout'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    description = models.TextField()
    model = models.ForeignKey(MLModel, on_delete=models.SET_NULL, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username} - {self.action} at {self.timestamp}"
