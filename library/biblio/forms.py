from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Utilisateur,CommentaireLivre,CommentairePodcast

class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True)
    avatar = forms.ImageField(required=False)
    
    class Meta:
        model = Utilisateur
        fields = ('username', 'email', 'password1', 'password2', 'avatar', 'bio')

class CommentaireLivreForm(forms.ModelForm):
    class Meta:
        model = CommentaireLivre
        fields = ('contenu',)
        widgets = {
            'contenu': forms.Textarea(attrs={'rows': 3})
        }

class CommentairePodcastForm(forms.ModelForm):
    class Meta:
        model = CommentairePodcast
        fields = ('contenu',)
        widgets = {
            'contenu': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control',
                'placeholder': 'Ajoutez votre commentaire...'
            })
        }
