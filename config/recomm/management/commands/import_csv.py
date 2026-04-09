import csv
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from recomm.models import Hotel, Restaurant, Activity

class Command(BaseCommand):
    help = 'Importe les données depuis les fichiers CSV'

    def handle(self, *args, **kwargs):
        # Chemin vers le dossier data (au même niveau que manage.py)
        data_dir = os.path.join(settings.BASE_DIR, 'data')

        # 1. Import des Hôtels
        hotel_file = os.path.join(data_dir, 'hotels_data_india.csv')
        with open(hotel_file, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                Hotel.objects.get_or_create(
                    city=row['City'].capitalize(),
                    name=row['Hotel Name'],
                    category=row['Category'],
                    address=row['Address'],
                    price=float(row['average price per night $']),
                    rating=float(row['rating']),
                    popularity=float(row['popularity_score'])
                )
        self.stdout.write(self.style.SUCCESS('Hôtels importés !'))

        # 2. Import des Restaurants
        restau_file = os.path.join(data_dir, 'restaurant.csv')
        with open(restau_file, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                Restaurant.objects.get_or_create(
                    city=row['City'].capitalize(),
                    name=row['Restaurant'],
                    price=float(row['Price']),
                    rating=float(row['Avg ratings']),
                    food_type=row['Food type'],
                    address=row['Address']
                )
        self.stdout.write(self.style.SUCCESS('Restaurants importés !'))

        # 3. Import des Activités
        act_file = os.path.join(data_dir, 'activity.csv')
        with open(act_file, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                Activity.objects.get_or_create(
                    city=row['city'].capitalize(),
                    name=row['activity_name'],
                    category=row['category'],
                    rating=float(row['rating']),
                    price=float(row['price $'])
                )
        self.stdout.write(self.style.SUCCESS('Activités importées !'))