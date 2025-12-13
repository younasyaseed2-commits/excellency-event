from django import forms
from .models import Student

class RegistrationForm(forms.ModelForm):
    class Meta:
        model = Student
        # Added 'payment_reference' to the list
        fields = ['name', 'student_class', 'gender', 'phone_number', 'subject', 'school_name', 'place', 'payment_reference']

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),

            # IDs connect to JavaScript for dropdown logic
            'student_class': forms.Select(attrs={'class': 'form-select', 'id': 'class-selector'}),
            'subject': forms.Select(attrs={'class': 'form-select', 'id': 'subject-selector'}),

            'gender': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'WhatsApp Number'}),
            'school_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'School Name'}),
            'place': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Place'}),

            # Payment Widget
            'payment_reference': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Transaction ID / GPay Number (Optional)'
            }),
        }