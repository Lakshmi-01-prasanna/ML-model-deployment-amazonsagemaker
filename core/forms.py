from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import MLModel


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control', 'placeholder': 'Email address'
    }))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
            field.widget.attrs['placeholder'] = field.label


class ModelUploadForm(forms.ModelForm):
    class Meta:
        model = MLModel
        fields = ['name', 'description', 'file']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Iris Classifier v1.0'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief description of your model...'}),
            'file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pkl,.joblib,.h5,.keras'}),
        }

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            ext = file.name.lower().split('.')[-1]
            if ext not in ['pkl', 'joblib', 'h5', 'keras']:
                raise forms.ValidationError("Only .pkl, .joblib, .h5, or .keras files are allowed.")
            if file.size > 500 * 1024 * 1024:  # 500MB limit
                raise forms.ValidationError("File size must be under 500MB.")
        return file
