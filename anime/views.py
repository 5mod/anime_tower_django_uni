from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.forms import AuthenticationForm
from .forms import OpinionForm
from .models import Anime, Category

# Create your views here.

def home(request):
    categories = Category.objects.all()
    slider_anime = Anime.objects.order_by('-id')[:5]  # آخر 5 أنميات للسلايدر
    latest_anime = Anime.objects.order_by('-id')[:8]  # آخر 8 أنميات بشكل عام
    
    # إنشاء قاموس لتخزين آخر 8 أنميات لكل تصنيف
    category_animes = {}
    for category in categories:
        category_animes[category] = category.animes.order_by('-id')[:8]  # تغيير هنا من anime_set إلى animes
    
    return render(request, 'anime/home.html', {
        'categories': categories,
        'category_animes': category_animes,
        'slider_anime': slider_anime,
        'latest_anime': latest_anime
    })

def category_detail(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    animes = category.animes.all()  # تغيير هنا من anime_set إلى animes
    return render(request, 'anime/category_detail.html', {'category': category, 'animes': animes})

def anime_detail(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)
    opinions = anime.opinions.all()
    if request.method == 'POST':
        opinion_form = OpinionForm(request.POST)
        if opinion_form.is_valid():
            new_opinion = opinion_form.save(commit=False)
            new_opinion.anime = anime
            new_opinion.user = request.user
            new_opinion.save()
            return redirect('anime_detail', anime_id=anime.id)
    else:
        opinion_form = OpinionForm()
    return render(request, 'anime/anime_detail.html', {'anime': anime, 'opinions': opinions, 'opinion_form': opinion_form})

@login_required
def add_opinion(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)
    if request.method == 'POST':
        form = OpinionForm(request.POST)
        if form.is_valid():
            opinion = form.save(commit=False)
            opinion.anime = anime
            opinion.user = request.user
            opinion.save()
            return redirect('anime_detail', anime_id=anime.id)
    return redirect('anime_detail', anime_id=anime.id)

def register(request):
    next_page = request.GET.get('next') or request.session.get('next', 'home')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, 'تم إنشاء الحساب بنجاح!')
            return redirect(next_page)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UserCreationForm()
    return render(request, 'anime/register.html', {'form': form, 'next': next_page})

def login(request):
    next_page = request.GET.get('next') or request.session.get('next', 'home')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            messages.success(request, 'تم تسجيل الدخول بنجاح!')
            return redirect(next_page)
        else:
            messages.error(request, 'خطأ في اسم المستخدم أو كلمة المرور.')
    else:
        form = AuthenticationForm()
    return render(request, 'anime/login.html', {'form': form, 'next': next_page})

def search_anime(request):
    query = request.GET.get('q')
    if query:
        results = Anime.objects.filter(Q(title__icontains=query) | Q(description__icontains=query))
    else:
        results = []
    return render(request, 'anime/search_results.html', {'results': results, 'query': query})

# أضف هذه الوظيفة الجديدة في نهاية الملف
def logout_view(request):
    next_page = request.GET.get('next') or request.META.get('HTTP_REFERER', 'home')
    auth_logout(request)
    messages.success(request, 'تم تسجيل الخروج بنجاح!')
    return redirect(next_page)
