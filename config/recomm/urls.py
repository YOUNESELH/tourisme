

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('destinations/', views.destination_list_view, name='destinations'),
    path('destination/<int:pk>/', views.destination_detail_view, name='destination_detail'),
    path('restaurant/<int:pk>/', views.restaurant_detail_view, name='restaurant_detail'),
    path('auth/', views.signup_view, name='auth'),
    path('preferences/', views.preferences_view, name='user_preferences'),
    path('recommendations/', views.recommendations_view, name='recommendations'),
    path('chatbot/', views.chatbot_view, name='chatbot'),
]