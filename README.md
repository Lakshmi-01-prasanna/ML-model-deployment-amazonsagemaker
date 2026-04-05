# MLDeploy — AWS SageMaker ML Deployment Platform

A full-stack Django web application for uploading, analyzing, and deploying machine learning models to AWS SageMaker.

---

## 🏗️ Architecture (4-Layer)

```
Client Layer       →  Django Templates + Bootstrap 5 + Chart.js
Application Layer  →  Django Views, Forms, Auth, Admin
ML Processing      →  scikit-learn / Keras / Matplotlib
Cloud Layer        →  AWS S3 + SageMaker + CloudWatch + IAM
```

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run migrations
```bash
python manage.py makemigrations core
python manage.py migrate
```

### 3. Create admin superuser
```bash
python manage.py createsuperuser
```

### 4. Start the server
```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000

---

## ⚙️ AWS Configuration

Set these environment variables before running (for real AWS deployment):

```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
export AWS_S3_BUCKET=your-s3-bucket-name
export SAGEMAKER_ROLE_ARN=arn:aws:iam::123456789:role/SageMakerRole
```

**Without AWS credentials**, the app runs in demo mode — all analysis and deployment actions are simulated locally.

---

## 📁 Project Structure

```
ml_deployment/
├── manage.py
├── requirements.txt
├── ml_deployment/
│   ├── settings.py         # All configuration
│   ├── urls.py             # Root URL routing
│   └── wsgi.py
├── core/
│   ├── models.py           # MLModel, Deployment, ActivityLog
│   ├── views.py            # 12 views: auth, dashboard, upload, analyze, deploy
│   ├── forms.py            # RegisterForm, LoginForm, ModelUploadForm
│   ├── utils.py            # ML analysis engine + graph generation + AWS utils
│   ├── admin.py            # Django admin panels
│   ├── urls.py             # App URLs
│   ├── templatetags/
│   │   └── core_tags.py    # Custom template filters
│   └── templates/core/
│       ├── base.html           # Sidebar layout (dark sci-fi theme)
│       ├── auth.html           # Login / Register
│       ├── dashboard.html      # Main dashboard with charts
│       ├── upload.html         # Drag & drop model upload
│       ├── analyze.html        # Model analysis page
│       ├── model_detail.html   # Metrics, graphs, deployment history
│       ├── model_list.html     # Card grid of all models
│       ├── deploy.html         # SageMaker deployment form
│       ├── deployments.html    # All endpoints list
│       ├── admin_dashboard.html # Staff-only admin panel
│       └── confirm_delete.html
└── media/
    ├── models/             # Uploaded model files
    └── graphs/             # Generated matplotlib graphs
```

---

## 🗄️ Database Schema

### MLModel
| Field | Type | Description |
|-------|------|-------------|
| user | FK(User) | Owner |
| name | CharField | Display name |
| file | FileField | .pkl/.joblib/.h5/.keras |
| accuracy | FloatField | 0-1 accuracy score |
| precision | FloatField | Precision metric |
| recall | FloatField | Recall metric |
| f1_score | FloatField | F1 score |
| dataset_info | JSONField | Samples, features, classes |
| graph_path | CharField | Path to accuracy graph |
| confusion_matrix_path | CharField | Path to CM graph |
| status | CharField | uploaded/analyzed/deployed/failed |
| s3_path | CharField | S3 URI after upload |

### Deployment
| Field | Type | Description |
|-------|------|-------------|
| model | FK(MLModel) | Associated model |
| endpoint_name | CharField | SageMaker endpoint name |
| endpoint_url | CharField | Invocations URL |
| status | CharField | pending/creating/active/failed |
| instance_type | CharField | ml.t2.medium, etc. |
| region | CharField | AWS region |

### ActivityLog
| Field | Type | Description |
|-------|------|-------------|
| user | FK(User) | Who performed action |
| action | CharField | upload/analyze/deploy/delete |
| description | TextField | Human-readable description |
| model | FK(MLModel) | Related model (optional) |

---

## 🔄 Workflow

```
1. Register / Login
2. Upload Model (.pkl / .joblib / .h5 / .keras)
3. Click "Analyze" → accuracy, precision, recall, F1 + graphs generated
4. Click "Deploy" → select instance type → uploaded to S3 → SageMaker endpoint created
5. Endpoint URL ready for inference calls
6. Admin monitors all users, models, deployments via /admin-panel/
```

---

## 🎨 UI Features

- **Dark sci-fi theme** — Space Grotesk + JetBrains Mono fonts
- **Responsive sidebar** with role-based navigation
- **Drag & drop** file upload with preview
- **Chart.js** accuracy comparison bar chart
- **matplotlib** training curves + confusion matrix (dark theme)
- **Activity feed** with action icons and timestamps
- **Copy-to-clipboard** endpoint URLs with toast notification

---

## 🔒 Security Notes

For production:
1. Change `SECRET_KEY` in settings.py
2. Set `DEBUG = False`
3. Configure proper `ALLOWED_HOSTS`
4. Use environment variables for all secrets
5. Set up proper IAM roles with least-privilege for SageMaker

---

## 📦 Supported Model Formats

| Extension | Framework | Auto-Loaded |
|-----------|-----------|-------------|
| `.pkl` | scikit-learn | ✅ |
| `.joblib` | scikit-learn | ✅ |
| `.h5` | TensorFlow/Keras | ✅ (requires tensorflow) |
| `.keras` | Keras native | ✅ (requires tensorflow) |
