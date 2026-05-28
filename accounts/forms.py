from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CASUser

class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    student_id = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2021-00001'}))
    course = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. BS Computer Science'}))
    year_level = forms.IntegerField(min_value=1, max_value=6, widget=forms.NumberInput(attrs={'class': 'form-control'}))
    load_slip = forms.ImageField(
        label='Load Slip (Current Semester)',
        help_text='Upload a clear photo of your current load slip for verification.',
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'})
    )

    class Meta:
        model = CASUser
        fields = ('username', 'first_name', 'last_name', 'email', 'student_id', 'course', 'year_level', 'load_slip', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ['username', 'password1', 'password2']:
            self.fields[field_name].widget.attrs['class'] = 'form-control'


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CASUser
        fields = ['first_name', 'last_name', 'email', 'course', 'year_level', 'profile_picture']
        widgets = {f: forms.TextInput(attrs={'class': 'form-control'}) for f in ['first_name', 'last_name', 'email', 'course']}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields:
            if not hasattr(self.fields[f].widget, 'attrs'):
                continue
            self.fields[f].widget.attrs.setdefault('class', 'form-control')
