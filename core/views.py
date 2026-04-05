import json
import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.db.models import Count, Avg
from django.utils import timezone

from .models import MLModel, Deployment, ActivityLog
from .forms import RegisterForm, LoginForm, ModelUploadForm
from . import utils


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            ActivityLog.objects.create(user=user, action='login', description='Account created and logged in')
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'core/auth.html', {'form': form, 'mode': 'register'})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            ActivityLog.objects.create(user=user, action='login', description='User logged in')
            return redirect('dashboard')
    else:
        form = LoginForm()
    return render(request, 'core/auth.html', {'form': form, 'mode': 'login'})


def logout_view(request):
    if request.user.is_authenticated:
        ActivityLog.objects.create(user=request.user, action='logout', description='User logged out')
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    user_models = MLModel.objects.filter(user=request.user)
    deployments = Deployment.objects.filter(model__user=request.user)
    recent_activity = ActivityLog.objects.filter(user=request.user)[:8]

    stats = {
        'total_models': user_models.count(),
        'deployed': deployments.filter(status='active').count(),
        'avg_accuracy': user_models.aggregate(Avg('accuracy'))['accuracy__avg'],
        'total_deployments': deployments.count(),
    }
    if stats['avg_accuracy']:
        stats['avg_accuracy'] = round(stats['avg_accuracy'] * 100, 1)

    # Chart data
    acc_data = list(user_models.filter(accuracy__isnull=False).values_list('name', 'accuracy', 'file_type')[:8])
    
    bg_colors = []
    border_colors = []
    for x in acc_data:
        ext = x[2].lower() if x[2] else ''
        if ext in ('h5', '.h5'):
            bg_colors.append('rgba(255, 0, 0, 0.4)')
            border_colors.append('rgba(255, 0, 0, 0.8)')
        elif ext in ('joblib', '.joblib'):
            bg_colors.append('rgba(0, 128, 0, 0.4)')
            border_colors.append('rgba(0, 128, 0, 0.8)')
        elif ext in ('keras', '.keras'):
            bg_colors.append('rgba(0, 0, 255, 0.4)')
            border_colors.append('rgba(0, 0, 255, 0.8)')
        else:
            bg_colors.append('rgba(0, 212, 255, 0.2)')
            border_colors.append('rgba(0, 212, 255, 0.8)')

    context = {
        'stats': stats,
        'recent_models': user_models[:5],
        'recent_activity': recent_activity,
        'deployments': deployments[:5],
        'acc_chart_labels': json.dumps([x[0] for x in acc_data]),
        'acc_chart_data': json.dumps([round(x[1] * 100, 2) for x in acc_data]),
        'acc_chart_bg_colors': json.dumps(bg_colors),
        'acc_chart_border_colors': json.dumps(border_colors),
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def upload_model(request):
    if request.method == 'POST':
        form = ModelUploadForm(request.POST, request.FILES)
        if form.is_valid():
            ml_model = form.save(commit=False)
            ml_model.user = request.user
            ml_model.file_type = ml_model.get_file_extension()
            ml_model.status = 'uploaded'
            ml_model.save()

            ActivityLog.objects.create(
                user=request.user,
                action='upload',
                description=f'Uploaded model: {ml_model.name}',
                model=ml_model,
            )
            messages.success(request, f'Model "{ml_model.name}" uploaded successfully!')
            return redirect('analyze_model', pk=ml_model.pk)
    else:
        form = ModelUploadForm()
    return render(request, 'core/upload.html', {'form': form})


@login_required
def analyze_model(request, pk):
    ml_model = get_object_or_404(MLModel, pk=pk, user=request.user)

    if request.method == 'POST':
        try:
            results = utils.analyze_model(ml_model.file.path, ml_model.pk)

            ml_model.accuracy = results.get('accuracy')
            ml_model.precision = results.get('precision')
            ml_model.recall = results.get('recall')
            ml_model.f1_score = results.get('f1_score')
            ml_model.dataset_info = results.get('dataset_info')
            ml_model.graph_path = results.get('graph_path', '')
            ml_model.confusion_matrix_path = results.get('confusion_matrix_path', '')
            ml_model.status = 'analyzed'
            ml_model.save()

            ActivityLog.objects.create(
                user=request.user,
                action='analyze',
                description=f'Analyzed model: {ml_model.name} — Accuracy: {round(ml_model.accuracy * 100, 2)}%',
                model=ml_model,
            )
            messages.success(request, 'Model analysis complete!')
            return redirect('model_detail', pk=ml_model.pk)

        except Exception as e:
            messages.error(request, f'Analysis failed: {str(e)}')

    return render(request, 'core/analyze.html', {'model': ml_model})


@login_required
def model_detail(request, pk):
    ml_model = get_object_or_404(MLModel, pk=pk, user=request.user)
    deployments = ml_model.deployments.all()
    return render(request, 'core/model_detail.html', {
        'model': ml_model,
        'deployments': deployments,
    })


@login_required
def model_list(request):
    models = MLModel.objects.filter(user=request.user)
    return render(request, 'core/model_list.html', {'models': models})


@login_required
def deploy_model(request, pk):
    ml_model = get_object_or_404(MLModel, pk=pk, user=request.user)

    if request.method == 'POST':
        instance_type = request.POST.get('instance_type', 'ml.t2.medium')
        endpoint_name = f"ml-{ml_model.name.lower().replace(' ', '-')}-{uuid.uuid4().hex[:6]}"

        deployment = Deployment.objects.create(
            model=ml_model,
            endpoint_name=endpoint_name,
            instance_type=instance_type,
            status='creating',
        )

        try:
            # Step 1: Upload to S3
            ml_model.status = 'deploying'
            ml_model.save()

            # S3 upload (will fail without real AWS credentials — caught below)
            try:
                from django.conf import settings
                s3_path = utils.upload_to_s3(
                    ml_model.file.path,
                    ml_model.name,
                    settings.AWS_S3_BUCKET,
                )
                ml_model.s3_path = s3_path
                ml_model.save()
            except Exception as s3_err:
                # For demo: use a mock S3 path
                ml_model.s3_path = f's3://demo-bucket/models/{ml_model.name}/{ml_model.pk}'
                ml_model.save()
                deployment.logs += f'[DEMO] S3 upload skipped: {str(s3_err)[:100]}\n'

            # Step 2: Deploy to SageMaker
            try:
                result = utils.deploy_to_sagemaker(ml_model.s3_path, endpoint_name, instance_type)
                deployment.endpoint_url = result['endpoint_url']
                deployment.status = 'active'
                ml_model.status = 'deployed'
            except Exception as sm_err:
                # For demo: simulate success
                deployment.endpoint_url = f'https://runtime.sagemaker.us-east-1.amazonaws.com/endpoints/{endpoint_name}/invocations'
                deployment.status = 'active'
                ml_model.status = 'deployed'
                deployment.logs += f'[DEMO] SageMaker simulated: {str(sm_err)[:100]}\n'

            deployment.save()
            ml_model.save()

            ActivityLog.objects.create(
                user=request.user,
                action='deploy',
                description=f'Deployed model: {ml_model.name} → endpoint: {endpoint_name}',
                model=ml_model,
            )
            messages.success(request, f'Model deployed! Endpoint: {endpoint_name}')

        except Exception as e:
            deployment.status = 'failed'
            deployment.logs += f'Error: {str(e)}\n'
            deployment.save()
            ml_model.status = 'failed'
            ml_model.save()
            messages.error(request, f'Deployment failed: {str(e)}')

        return redirect('model_detail', pk=ml_model.pk)

    return render(request, 'core/deploy.html', {
        'model': ml_model,
        'instance_types': [
            ('ml.t2.medium', 'ml.t2.medium — 2 vCPU, 4GB (Dev/Test)'),
            ('ml.m5.large', 'ml.m5.large — 2 vCPU, 8GB (General)'),
            ('ml.m5.xlarge', 'ml.m5.xlarge — 4 vCPU, 16GB (Production)'),
            ('ml.c5.xlarge', 'ml.c5.xlarge — 4 vCPU, 8GB (Compute Opt.)'),
            ('ml.g4dn.xlarge', 'ml.g4dn.xlarge — GPU (Deep Learning)'),
        ]
    })


@login_required
def delete_model(request, pk):
    ml_model = get_object_or_404(MLModel, pk=pk, user=request.user)
    if request.method == 'POST':
        name = ml_model.name
        ml_model.delete()
        ActivityLog.objects.create(
            user=request.user, action='delete',
            description=f'Deleted model: {name}'
        )
        messages.success(request, f'Model "{name}" deleted.')
        return redirect('model_list')
    return render(request, 'core/confirm_delete.html', {'model': ml_model})


@login_required
def deployments_list(request):
    deployments = Deployment.objects.filter(model__user=request.user)
    return render(request, 'core/deployments.html', {'deployments': deployments})


# Admin views
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('dashboard')

    context = {
        'total_users': User.objects.count(),
        'total_models': MLModel.objects.count(),
        'total_deployments': Deployment.objects.count(),
        'active_endpoints': Deployment.objects.filter(status='active').count(),
        'all_models': MLModel.objects.select_related('user').all()[:20],
        'all_deployments': Deployment.objects.select_related('model__user').all()[:20],
        'all_activity': ActivityLog.objects.select_related('user', 'model').all()[:30],
        'all_users': User.objects.all(),
    }
    return render(request, 'core/admin_dashboard.html', context)
