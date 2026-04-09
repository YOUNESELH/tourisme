from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .models import Hotel, Restaurant, Activity, UserPreference
from .forms import PreferenceForm, CustomUserCreationForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import authenticate, login as auth_login
from .utiles import get_smart_recommendations
import json

# 1. Page de base / Accueil
def home_view(request):
    # On affiche quelques destinations à la une
    hotels = Hotel.objects.all()[:3]
    return render(request, 'pages/index.html', {'hotels': hotels})

# 2. Liste de toutes les destinations
def destination_list_view(request):
    hotels = Hotel.objects.all()
    restaurants = Restaurant.objects.all()
    
    # Recherche générale (cherche dans hôtels ET restaurants)
    search_query = request.GET.get('search', '')
    if search_query:
        # filter both models by query keyword
        hotels = hotels.filter(name__icontains=search_query) | hotels.filter(city__icontains=search_query)
        restaurants = restaurants.filter(name__icontains=search_query) | restaurants.filter(city__icontains=search_query) | restaurants.filter(food_type__icontains=search_query)

        # if query appears to target restaurant names (no hotel name match), hide hotels
        # prevents hotels showing up ahead when user looks for a specific restaurant
        if restaurants.exists():
            hotel_name_matches = Hotel.objects.filter(name__icontains=search_query)
            if not hotel_name_matches.exists():
                hotels = Hotel.objects.none()
    
    # Filtre par ville (s'applique aux deux)
    city_filter = request.GET.get('city', '')
    if city_filter:
        hotels = hotels.filter(city__icontains=city_filter)
        restaurants = restaurants.filter(city__icontains=city_filter)
    
    # Filtres spécifiques aux hôtels
    category_filter = request.GET.get('category', '')
    if category_filter:
        hotels = hotels.filter(category__icontains=category_filter)
    
    price_min = request.GET.get('price_min', '')
    if price_min:
        try:
            hotels = hotels.filter(price__gte=float(price_min))
        except:
            pass
    
    price_max = request.GET.get('price_max', '')
    if price_max:
        try:
            hotels = hotels.filter(price__lte=float(price_max))
        except:
            pass
    
    rating_min = request.GET.get('rating_min', '')
    if rating_min:
        try:
            hotels = hotels.filter(rating__gte=float(rating_min))
            restaurants = restaurants.filter(rating__gte=float(rating_min))
        except:
            pass
    
    # Filtres spécifiques aux restaurants
    food_type_filter = request.GET.get('food_type', '')
    if food_type_filter:
        restaurants = restaurants.filter(food_type__icontains=food_type_filter)
    
    # Récupérer les villes et catégories uniques
    cities = Hotel.objects.values_list('city', flat=True).distinct()
    categories = Hotel.objects.values_list('category', flat=True).distinct()
    food_types = Restaurant.objects.values_list('food_type', flat=True).distinct()
    
    # determine whether restaurants should be prioritized in rendering
    restaurant_priority = False
    if search_query:
        if restaurants.exists() and not hotels.exists():
            restaurant_priority = True

    context = {
        'hotels': hotels,
        'restaurants': restaurants,
        'cities': cities,
        'categories': categories,
        'food_types': food_types,
        'search_query': search_query,
        'city_filter': city_filter,
        'category_filter': category_filter,
        'price_min': price_min,
        'price_max': price_max,
        'rating_min': rating_min,
        'food_type_filter': food_type_filter,
        'restaurant_priority': restaurant_priority,
    }
    
    return render(request, 'pages/destinations.html', context)

# 3. Détails d'une destination spécifique
def destination_detail_view(request, pk):
    hotel = get_object_or_404(Hotel, pk=pk)
    # On peut suggérer des restos dans la même ville
    nearby_restaurants = Restaurant.objects.filter(city=hotel.city)[:3]
    return render(request, 'pages/destination_detail.html', {
        'hotel': hotel,
        'restaurants': nearby_restaurants
    })

# 2. Formulaire de préférences
@login_required
def preferences_view(request):
    pref, _ = UserPreference.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = PreferenceForm(request.POST, instance=pref)
        if form.is_valid():
            form.save()
            return redirect('recommendations')
    else:
        form = PreferenceForm(instance=pref)
    
    return render(request, 'pages/preferences.html', {'form': form})

# 3. Page de Résultats (IA)
@login_required
def recommendations_view(request):
    try:
        user_pref = UserPreference.objects.get(user=request.user)
        hotels, restaurants, activities = get_smart_recommendations(user_pref)
        # Récupérer la liste des villes présentes dans les recommandations
        cities = sorted({
            *(h.city for h in hotels if getattr(h, 'city', None)),
            *(r.city for r in restaurants if getattr(r, 'city', None)),
            *(a.city for a in activities if getattr(a, 'city', None)),
        })

        # Carte statique des apps de mobilité par ville (modifiable ici)
        mobility_map = {
            # exemples pour quelques grandes villes (nomins sensibles à la casse)
            'Delhi': [
                {'name': 'InDrive', 'official_website': 'https://indriver.com'},
                {'name': 'Ola', 'official_website': 'https://www.olacabs.com'},
            ],
            'Mumbai': [
                {'name': 'Uber', 'official_website': 'https://www.uber.com'},
                {'name': 'InDrive', 'official_website': 'https://indriver.com'},
            ],
            'Bengaluru': [
                {'name': 'Ola', 'official_website': 'https://www.olacabs.com'},
                {'name': 'Uber', 'official_website': 'https://www.uber.com'},
            ],
        }

        # Par défaut, si une ville n'a pas d'entrée explicite, proposer une liste minimale
        default_apps = [
            {'name': 'InDrive', 'official_website': 'https://indriver.com'},
            {'name': 'Uber', 'official_website': 'https://www.uber.com'},
        ]

        # Construire une carte complète pour les villes détectées
        full_map = {}
        for city in cities:
            full_map[city] = mobility_map.get(city, default_apps)

        context = {
            'hotels': hotels,
            'restaurants': restaurants,
            'activities': activities,
            'user_pref': user_pref,
            'cities': cities,
            'mobility_json': json.dumps(full_map),
        }
        return render(request, 'pages/recommendations.html', context)
    except UserPreference.DoesNotExist:
        return redirect('user_preferences')

# 4. Page d'Inscription (Auth)
def signup_view(request):
    # Combined auth page: supports login and signup
    signup_form = CustomUserCreationForm()
    login_form = AuthenticationForm()

    if request.method == 'POST':
        if request.POST.get('action') == 'login':
            login_form = AuthenticationForm(request, data=request.POST)
            if login_form.is_valid():
                user = login_form.get_user()
                auth_login(request, user)
                next_url = request.POST.get('next') or request.GET.get('next') or 'recommendations'
                return redirect(next_url)
        else:
            signup_form = CustomUserCreationForm(request.POST)
            if signup_form.is_valid():
                user = signup_form.save()
                auth_login(request, user)
                return redirect('user_preferences')

    return render(request, 'pages/auth.html', {
        'signup_form': signup_form,
        'login_form': login_form,
    })

# 5. Page de Déconnexion
def logout_view(request):
    logout(request)
    return redirect('home')

# 6. Page Chatbot
def chatbot_view(request):
    return render(request, 'pages/chatbot.html')

# 7. Détails d'un restaurant

def restaurant_detail_view(request, pk):
    restau = get_object_or_404(Restaurant, pk=pk)
    return render(request, 'pages/restaurant_detail.html', {'restaurant': restau})