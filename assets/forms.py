from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import MaintenanceLog, User


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email',)


class MaintenanceLogForm(forms.ModelForm):
    class Meta:
        model = MaintenanceLog
        fields = ['service_date', 'description', 'cost']
