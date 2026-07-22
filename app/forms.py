from django import forms
from .models import ContactMessage

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'message']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control mb-3 shadow-sm',
                'placeholder': 'Enter your full name',
                'style': 'border-radius:10px;',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control mb-3 shadow-sm',
                'placeholder': 'Enter your email',
                'style': 'border-radius:10px;',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control mb-3 shadow-sm',
                'placeholder': 'Write your message here',
                'rows': 5,
                'style': 'border-radius:10px;',
            }),
        }
