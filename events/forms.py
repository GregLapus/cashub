from django import forms
from .models import Event, EventAttachment

class EventProposalForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'event_date', 'end_date', 'time_start', 'time_end', 'venue', 'budget', 'expected_participants']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'time_start': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'time_end': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'venue': forms.TextInput(attrs={'class': 'form-control'}),
            'budget': forms.NumberInput(attrs={'class': 'form-control'}),
            'expected_participants': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class EventReviewForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['admin_feedback']
        widgets = {
            'admin_feedback': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Write feedback or reason for decision...'}),
        }
