from django import forms
from .models import FinancialRecord
from events.models import Event


class FinancialRecordForm(forms.ModelForm):
    class Meta:
        model = FinancialRecord
        fields = ['record_type', 'category', 'amount', 'description', 'event', 'date', 'receipt']
        widgets = {
            'record_type': forms.Select(attrs={'class': 'ap-input'}),
            'category': forms.Select(attrs={'class': 'ap-input'}),
            'amount': forms.NumberInput(attrs={'class': 'ap-input'}),
            'description': forms.Textarea(attrs={'class': 'ap-input', 'rows': 3}),
            'event': forms.Select(attrs={'class': 'ap-input'}),
            'date': forms.DateInput(attrs={'class': 'ap-input', 'type': 'date'}),
            'receipt': forms.FileInput(attrs={'class': 'ap-input'}),
        }

    def __init__(self, *args, org=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['event'].required = False
        self.fields['event'].empty_label = '— No specific event —'
        if org is not None:
            # Org-scoped: show only that org's approved events
            self.fields['event'].queryset = Event.objects.filter(
                organization=org, status='approved'
            )
        else:
            # CAS General: show only org-less approved events
            self.fields['event'].queryset = Event.objects.filter(
                organization__isnull=True, status='approved'
            )

