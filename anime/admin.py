from django.contrib import admin
from .models import Category, Anime, Comment

# Register your models here.

admin.site.register(Category)
admin.site.register(Anime)
admin.site.register(Comment)
