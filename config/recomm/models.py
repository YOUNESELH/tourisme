from django.db import models
from django.contrib.auth.models import User

class Hotel(models.Model):
    city = models.CharField(max_length=100)
    category = models.CharField(max_length=50) # ex: 4 Star
    name = models.CharField(max_length=255)
    address = models.TextField()
    price = models.FloatField()
    rating = models.FloatField()
    popularity = models.FloatField()
    image = models.ImageField(upload_to='hotels/', blank=True, null=True, verbose_name='Image de l\'hôtel')

class Restaurant(models.Model):
    city = models.CharField(max_length=100)
    name = models.CharField(max_length=255)
    price = models.FloatField()
    rating = models.FloatField()
    food_type = models.CharField(max_length=100)
    address = models.TextField()
    image = models.ImageField(upload_to='restaurants/', blank=True, null=True, verbose_name='Image du restaurant')

class Activity(models.Model):
    city = models.CharField(max_length=100)
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=100)
    rating = models.FloatField()
    price = models.FloatField()
    image = models.ImageField(upload_to='activities/', blank=True, null=True, verbose_name='Image de l\'activité')

class UserPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    food_type = models.CharField(max_length=100, blank=True, default='Indien')
    hotel_category = models.CharField(max_length=50, blank=True, default='3 Star')
    budget = models.FloatField(blank=True, default=5000.0)
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=20, blank=True, verbose_name='Numéro de téléphone')
    
    def __str__(self):
        return f"Profil de {self.user.username}"