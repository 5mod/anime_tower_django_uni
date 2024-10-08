from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.db.models import Q, Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from .forms import OpinionForm
from .models import Anime, Category, Opinion  # أضف Opinion هنا
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import reverse
from django.template.loader import render_to_string
from django.core.paginator import Paginator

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
    opinions = anime.opinions.filter(parent=None).prefetch_related(
        Prefetch('replies', queryset=Opinion.objects.order_by('created_at'))
    ).order_by('-created_at')
    
    paginator = Paginator(opinions, 10)  # Show 10 opinions per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    if request.method == 'POST':
        opinion_form = OpinionForm(request.POST)
        if opinion_form.is_valid():
            new_opinion = opinion_form.save(commit=False)
            new_opinion.anime = anime
            new_opinion.user = request.user
            parent_id = request.POST.get('parent_id')
            if parent_id:
                new_opinion.parent = Opinion.objects.get(id=parent_id)
            new_opinion.save()
            return redirect('anime_detail', anime_id=anime.id)
    else:
        opinion_form = OpinionForm()
    
    return render(request, 'anime/anime_detail.html', {
        'anime': anime,
        'page_obj': page_obj,
        'opinion_form': opinion_form
    })

@login_required
def add_opinion(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)
    if request.method == 'POST':
        form = OpinionForm(request.POST)
        if form.is_valid():
            opinion = form.save(commit=False)
            opinion.anime = anime
            opinion.user = request.user
            parent_id = request.POST.get('parent_id')
            if parent_id:
                opinion.parent = Opinion.objects.get(id=parent_id)
            opinion.save()
            
            # Render the new opinion as HTML
            opinion_html = render_to_string('anime/opinion_tree.html', {'opinion': opinion, 'user': request.user})
            
            return JsonResponse({
                'success': True,
                'opinion_html': opinion_html
            })
    return JsonResponse({'success': False})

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

# أضف هذه الوظيفة الجديدة في نهاية الملف
def logout_view(request):
    next_page = request.GET.get('next') or reverse('home')
    auth_logout(request)
    messages.success(request, 'تم تسجيل الخروج بنجاح. نتمنى أن نراك قريبًا!')
    return redirect(next_page)

# أضف هذه الدالة الجديدة
def store_next_page(request):
    next_page = request.GET.get('next', 'home')
    request.session['next'] = next_page
    return redirect('login')

# Add this new view
def load_more_opinions(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)
    opinions = anime.opinions.filter(parent=None).prefetch_related(
        Prefetch('replies', queryset=Opinion.objects.order_by('created_at'))
    ).order_by('-created_at')
    
    paginator = Paginator(opinions, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    opinions_html = render_to_string('anime/opinions_list.html', {'page_obj': page_obj, 'user': request.user})
    
    return JsonResponse({
        'opinions_html': opinions_html,
        'has_next': page_obj.has_next(),
        'next_page_number': page_obj.next_page_number() if page_obj.has_next() else None,
    })

# تعديل الدالة load_more_replies
def load_more_replies(request, opinion_id):
    print(f"Loading more replies for opinion: {opinion_id}")
    parent_opinion = get_object_or_404(Opinion, id=opinion_id)
    replies = parent_opinion.replies.all().prefetch_related(
        Prefetch('replies', queryset=Opinion.objects.order_by('created_at'))
    ).order_by('created_at')
    
    paginator = Paginator(replies, 2)  # تحميل ردين في كل مرة
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    print(f"Page number: {page_number}, Has next: {page_obj.has_next()}")
    
    replies_html = render_to_string('anime/opinion_tree.html', {
        'opinions': page_obj,
        'user': request.user,
        'is_reply': True,
        'parent_id': parent_opinion.id
    })
    
    response_data = {
        'replies_html': replies_html,
        'has_next': page_obj.has_next(),
        'next_page_number': page_obj.next_page_number() if page_obj.has_next() else None,
        'remaining_replies': paginator.count - (int(page_number) * 2),
    }
    print("Response data:", response_data)
    return JsonResponse(response_data)

def anime_episodes(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)
    episodes = anime.episodes.all()
    return render(request, 'anime/anime_episodes.html', {'anime': anime, 'episodes': episodes})