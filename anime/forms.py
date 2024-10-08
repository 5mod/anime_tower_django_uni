from django import forms
from .models import Anime, Category, Opinion
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User



class OpinionForm(forms.ModelForm):
    class Meta:
        model = Opinion
        fields = ['content']

    def save(self, commit=True, anime=None, user=None, parent_id=None):
        opinion = super().save(commit=False)
        if anime:
            opinion.anime = anime
        if user:
            opinion.user = user
        if parent_id:
            opinion.parent = Opinion.objects.get(id=parent_id)
        if commit:
            opinion.save()
        return opinion

class AnimeForm(forms.ModelForm):
    class Meta:
        model = Anime
        fields = ['title', 'description', 'category', 'rating', 'episode_count', 'poster']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }