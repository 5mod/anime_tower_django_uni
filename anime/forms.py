from django import forms
from .models import Anime, Category, Comment

class AnimeForm(forms.ModelForm):
    class Meta:
        model = Anime
        fields = ['title', 'description', 'category', 'rating', 'episodes']

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3}),
        }