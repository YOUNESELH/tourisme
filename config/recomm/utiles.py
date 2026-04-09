import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler
from .models import Hotel, Restaurant, Activity

def get_smart_recommendations(user_pref):
    # --- PARTIE HÔTELS (Algorithme du Notebook) ---
    hotels_qs = Hotel.objects.all()
    if not hotels_qs.exists():
        return [], [], []
    
    df_hotels = pd.DataFrame(list(hotels_qs.values()))
    
    # Normalisation
    scaler = MinMaxScaler()
    features = ['price', 'rating', 'popularity']
    df_hotels[features] = scaler.fit_transform(df_hotels[features])
    
    # Création du profil utilisateur basé sur UserPreference
    # On cherche : prix proche du budget, note max (1.0), popularité max (1.0)
    price_min = hotels_qs.order_by('price')[0].price
    price_max = hotels_qs.order_by('-price')[0].price
    
    # Éviter la division par zéro
    price_range = price_max - price_min if price_max > price_min else 1.0
    user_budget_scaled = (user_pref.budget - price_min) / price_range
    user_budget_scaled = max(0, min(1, user_budget_scaled))  # Clamp entre 0 et 1
    
    user_vector = np.array([[user_budget_scaled, 1.0, 1.0]])
    
    # Calcul de similitude
    hotel_matrix = df_hotels[features].values
    similarities = cosine_similarity(user_vector, hotel_matrix)[0]
    df_hotels['similarity'] = similarities * 100  # Convertir en pourcentage
    
    # Top 6 Hôtels - récupérer les IDs et scores
    top_hotels_df = df_hotels.sort_values(by='similarity', ascending=False).head(6)
    
    # Récupérer les vrais objets Hotel avec les vraies valeurs
    top_hotels = []
    for _, row in top_hotels_df.iterrows():
        hotel = Hotel.objects.get(id=row['id'])
        # Ajouter la similarité au dictionnaire
        hotel_dict = {
            'id': hotel.id,
            'name': hotel.name,
            'city': hotel.city,
            'address': hotel.address,
            'price': hotel.price,
            'rating': hotel.rating,
            'popularity': hotel.popularity,
            'image_url': hotel.image.url if hotel.image else None,
            'similarity': row['similarity']
        }
        top_hotels.append(hotel_dict)

    # --- PARTIE RESTAURANTS (Filtrage par goût) ---
    top_restaurants = Restaurant.objects.filter(
        food_type__icontains=user_pref.food_type
    ).order_by('-rating')[:3]
    
    # Si aucun restaurant ne correspond, afficher les mieux notés
    if not top_restaurants:
        top_restaurants = Restaurant.objects.all().order_by('-rating')[:3]

    # --- PARTIE ACTIVITÉS ---
    top_activities = Activity.objects.all().order_by('-rating')[:3]

    return top_hotels, top_restaurants, top_activities