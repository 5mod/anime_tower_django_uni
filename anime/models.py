from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.signals import pre_delete
from django.dispatch import receiver
import os

# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class Anime(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='animes')
    rating = models.DecimalField(
        max_digits=3, 
        decimal_places=1,
        validators=[
            MinValueValidator(1.0, message="التقييم يجب أن يكون 1.0 على الأقل"),
            MaxValueValidator(10.0, message="التقييم يجب أن يكون 10.0 على الأكثر")
        ]
    )
    episode_count = models.IntegerField()  # تم تغيير الاسم من 'episodes' إلى 'episode_count'
    poster = models.ImageField(upload_to='posters/', null=True, blank=True)  # This will store images in media/posters/
    
    def __str__(self):
        return self.title

@receiver(pre_delete, sender=Anime)
def delete_anime_poster(sender, instance, **kwargs):
    # حذف ملف الـ poster إذا كان موجودًا
    if instance.poster:
        if os.path.isfile(instance.poster.path):
            os.remove(instance.poster.path)

class Episode(models.Model):
    anime = models.ForeignKey(Anime, related_name='episodes', on_delete=models.CASCADE)
    number = models.IntegerField()
    watch_link = models.URLField()
    download_link = models.URLField()

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f"{self.anime.title} - Episode {self.number}"

class Opinion(models.Model):
    anime = models.ForeignKey(Anime, on_delete=models.CASCADE, related_name='opinions')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')

    def __str__(self):
        return f"Opinion by {self.user.username} on {self.anime.title}"
