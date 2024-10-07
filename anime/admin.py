from django.contrib import admin
from .models import Category, Anime, Episode, Opinion

class EpisodeInline(admin.TabularInline):
    model = Episode
    extra = 1

class AnimeAdmin(admin.ModelAdmin):
    inlines = [EpisodeInline]
    list_display = ('title', 'category', 'rating', 'episode_count')
    list_filter = ('category', 'rating')
    search_fields = ('title', 'description')

admin.site.register(Category)
admin.site.register(Anime, AnimeAdmin)
admin.site.register(Opinion)
admin.site.register(Episode)
