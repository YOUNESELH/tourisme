from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserPreference, UserProfile

class PreferenceForm(forms.ModelForm):
    class Meta:
        model = UserPreference
        fields = ['food_type', 'hotel_category', 'budget']
        widgets = {
            'food_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Italienne, Marocaine...'}),
            'hotel_category': forms.Select(attrs={'class': 'form-control'}, choices=[
                ('3 Star', '3 Étoiles'),
                ('4 Star', '4 Étoiles'),
                ('5 Star', '5 Étoiles'),
            ]),
            'budget': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Votre budget max ($)'}),
        }

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600',
            'placeholder': 'exemple@email.com'
        })
    )
    phone_number = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600',
            'placeholder': '+212 6XX XXX XXX'
        })
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'phone_number', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ajouter les styles personnalisés aux champs de mot de passe
        self.fields['username'].widget.attrs.update({
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600',
            'placeholder': 'Nom d\'utilisateur'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600',
            'placeholder': 'Mot de passe'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600',
            'placeholder': 'Confirmer le mot de passe'
        })
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Un compte avec cet email existe déjà.')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Créer le profil utilisateur avec le téléphone
            UserProfile.objects.get_or_create(
                user=user,
                defaults={'phone_number': self.cleaned_data.get('phone_number', '')}
            )
        return user