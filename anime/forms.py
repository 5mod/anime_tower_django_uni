from django import forms
from .models import Anime, Category, Opinion
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

# class UserRegisterForm(UserCreationForm):
#     email = forms.EmailField()
#     class Meta:
#         model = User
#         fields = ['username', 'email', 'password1', 'password2']

# class AnimeForm(forms.ModelForm):
#     class Meta:
#         model = Anime
#         fields = ['title', 'description', 'category', 'rating', 'episodes']

# class CategoryForm(forms.ModelForm):
#     class Meta:
#         model = Category
#         fields = ['name']

class OpinionForm(forms.ModelForm):
    class Meta:
        model = Opinion
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3}),
        }

class AnimeForm(forms.ModelForm):
    class Meta:
        model = Anime
        fields = ['title', 'description', 'category', 'rating', 'episodes', 'poster']
        widgets = {
            'rating': forms.NumberInput(attrs={'step': '0.1', 'min': '1', 'max': '10'})
        }