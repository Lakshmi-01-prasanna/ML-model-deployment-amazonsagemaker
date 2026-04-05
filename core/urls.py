from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('models/', views.model_list, name='model_list'),
    path('models/upload/', views.upload_model, name='upload_model'),
    path('models/<int:pk>/', views.model_detail, name='model_detail'),
    path('models/<int:pk>/analyze/', views.analyze_model, name='analyze_model'),
    path('models/<int:pk>/deploy/', views.deploy_model, name='deploy_model'),
    path('models/<int:pk>/delete/', views.delete_model, name='delete_model'),
    path('deployments/', views.deployments_list, name='deployments_list'),
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
]
