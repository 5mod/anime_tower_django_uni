from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.db.models import Q, Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import reverse
from django.template.loader import render_to_string
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from .forms import OpinionForm
from .models import Anime, Category, Opinion

def home(request):
    categories = Category.objects.all()
    slider_anime = Anime.objects.order_by('-id')[:5]
    latest_anime = Anime.objects.order_by('-id')[:8]
    
    category_animes = {}
    for category in categories:
        category_animes[category] = category.animes.order_by('-id')[:8]
    
    return render(request, 'anime/home.html', {
        'categories': categories,
        'category_animes': category_animes,
        'slider_anime': slider_anime,
        'latest_anime': latest_anime
    })

def category_detail(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    animes = category.animes.all()
    return render(request, 'anime/category_detail.html', {'category': category, 'animes': animes})

def anime_detail(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)
    opinions = anime.opinions.all().order_by('-created_at')
    
    if request.method == 'POST' and request.user.is_authenticated:
        opinion_form = OpinionForm(request.POST)
        if opinion_form.is_valid():
            new_opinion = opinion_form.save(commit=False)
            new_opinion.anime = anime
            new_opinion.user = request.user
            new_opinion.save()
            return redirect('anime_detail', anime_id=anime.id)
    else:
        opinion_form = OpinionForm()
    
    context = {
        'anime': anime,
        'opinions': opinions,
        'opinion_form': opinion_form
    }
    return render(request, 'anime/anime_detail.html', context)

@login_required
def add_opinion(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)
    if request.method == 'POST':
        form = OpinionForm(request.POST)
        if form.is_valid():
            new_opinion = form.save(commit=False)
            new_opinion.anime = anime
            new_opinion.user = request.user
            new_opinion.save()
    return redirect('anime_detail', anime_id=anime.id)

def register(request):
    next_page = request.GET.get('next') or request.POST.get('next') or reverse('home')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, 'تم إنشاء الحساب بنجاح!')
            return HttpResponseRedirect(next_page)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UserCreationForm()
    return render(request, 'anime/register.html', {'form': form, 'next': next_page})

def login(request):
    next_page = request.GET.get('next') or request.POST.get('next') or reverse('home')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            messages.success(request, 'تم تسجيل الدخول بنجاح!')
            return HttpResponseRedirect(next_page)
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

def logout_view(request):
    next_page = request.GET.get('next') or reverse('home')
    auth_logout(request)
    messages.success(request, 'تم تسجيل الخروج بنجاح. نتمنى أن نراك قريبًا!')
    return redirect(next_page)

def store_next_page(request):
    next_page = request.GET.get('next', 'home')
    request.session['next'] = next_page
    return redirect('login')

def anime_episodes(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)
    episodes = anime.episodes.all()
    return render(request, 'anime/anime_episodes.html', {'anime': anime, 'episodes': episodes})
