from django.contrib import admin
from .models import Hotel, Restaurant, Activity, UserPreference, UserProfile

class HotelAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'category', 'price', 'rating']
    list_filter = ['city', 'category']
    search_fields = ['name', 'city']
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'city', 'address')
        }),
        ('Détails', {
            'fields': ('category', 'price', 'rating', 'popularity')
        }),
        ('Image', {
            'fields': ('image',)
        }),
    )

class RestaurantAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'food_type', 'price', 'rating']
    list_filter = ['city', 'food_type']
    search_fields = ['name', 'city']
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'city', 'address')
        }),
        ('Détails', {
            'fields': ('food_type', 'price', 'rating')
        }),
        ('Image', {
            'fields': ('image',)
        }),
    )

class ActivityAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'category', 'price', 'rating']
    list_filter = ['city', 'category']
    search_fields = ['name', 'city']
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'city')
        }),
        ('Détails', {
            'fields': ('category', 'price', 'rating')
        }),
        ('Image', {
            'fields': ('image',)
        }),
    )

class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'food_type', 'hotel_category', 'budget']
    list_filter = ['food_type', 'hotel_category']
    search_fields = ['user__username']

class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone_number']
    search_fields = ['user__username', 'phone_number']

admin.site.register(Hotel, HotelAdmin)
admin.site.register(Restaurant, RestaurantAdmin)
admin.site.register(Activity, ActivityAdmin)
admin.site.register(UserPreference, UserPreferenceAdmin)
admin.site.register(UserProfile, UserProfileAdmin)
