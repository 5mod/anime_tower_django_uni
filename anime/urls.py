from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    path('category/<int:category_id>/', views.category_detail, name='category_detail'),
    path('anime/<int:anime_id>/', views.anime_detail, name='anime_detail'),
    path('login/', auth_views.LoginView.as_view(template_name='anime/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),  # تأكد من عدم استخدام next_page هنا
    path('register/', views.register, name='register'),
    path('anime/<int:anime_id>/add_comment/', views.add_comment, name='add_comment'),
    path('search/', views.search_anime, name='search_anime'),
]