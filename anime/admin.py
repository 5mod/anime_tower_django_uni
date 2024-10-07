from django.contrib import admin
from .models import Category, Anime, Opinion

# Register your models here.

admin.site.register(Category)
admin.site.register(Anime)
admin.site.register(Opinion)
