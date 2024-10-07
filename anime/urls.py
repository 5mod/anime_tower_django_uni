from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('category/<int:category_id>/', views.category_detail, name='category_detail'),
    path('anime/<int:anime_id>/', views.anime_detail, name='anime_detail'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),
    path('anime/<int:anime_id>/add_opinion/', views.add_opinion, name='add_opinion'),
    path('search/', views.search_anime, name='search_anime'),
    path('anime/<int:anime_id>/load_more_opinions/', views.load_more_opinions, name='load_more_opinions'),
    path('opinion/<int:opinion_id>/load_more_replies/', views.load_more_replies, name='load_more_replies'),
    path('anime/<int:anime_id>/episodes/', views.anime_episodes, name='anime_episodes'),
]