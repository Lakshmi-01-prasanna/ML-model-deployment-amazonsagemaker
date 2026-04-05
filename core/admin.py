from django.contrib import admin
from .models import MLModel, Deployment, ActivityLog


@admin.register(MLModel)
class MLModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'status', 'accuracy', 'uploaded_at']
    list_filter = ['status', 'file_type', 'uploaded_at']
    search_fields = ['name', 'user__username']
    readonly_fields = ['uploaded_at', 'updated_at']


@admin.register(Deployment)
class DeploymentAdmin(admin.ModelAdmin):
    list_display = ['endpoint_name', 'model', 'status', 'instance_type', 'deployed_at']
    list_filter = ['status', 'instance_type']
    search_fields = ['endpoint_name', 'model__name']


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'description', 'timestamp']
    list_filter = ['action', 'timestamp']
    search_fields = ['user__username', 'description']
