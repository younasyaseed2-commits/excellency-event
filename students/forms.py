from django import forms
from .models import Student


class RegistrationForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'student_class', 'gender', 'phone_number', 'subject', 'school_name', 'place']

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),

            # CRITICAL: This ID 'class-selector' connects to your JavaScript
            'student_class': forms.Select(attrs={'class': 'form-select', 'id': 'class-selector'}),

            'gender': forms.RadioSelect(attrs={'class': 'form-check-input'}),

            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'WhatsApp Number'}),

            # This ID 'subject-selector' allows JS to populate the dropdown
            'subject': forms.Select(attrs={'class': 'form-select', 'id': 'subject-selector'}),

            'school_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'School Name'}),
            'place': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Place'}),
        }