from django import forms
from .models import Freelancer

class Freelancer(forms.ModelForm):
    class Meta:
        models=Freelancer
        fields=['name','skill']