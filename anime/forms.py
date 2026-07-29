from django import forms
from .models import Anime, Category, Opinion
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User



class OpinionForm(forms.ModelForm):
    class Meta:
        model = Opinion
        fields = ['content']


# class AnimeForm(forms.ModelForm):
#     class Meta:
#         model = Anime
#         fields = ['title', 'description', 'category', 'rating', 'episode_count', 'poster']
#         widgets = {
#             'description': forms.Textarea(attrs={'rows': 3}),
#         }