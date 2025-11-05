from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.conf import settings


# Create your models here.
class Genre(models.Model):
    type = models.CharField(max_length=200)
    date_ajout = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_ajout']

    def __str__(self):
        return self.type


class Livre(models.Model):
    titre = models.CharField(max_length=200)
    auteur = models.CharField(max_length=200)
    description = models.TextField()
    genre = models.ForeignKey(Genre, related_name='livre', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='biblio/images/',max_length=5000,blank=True,null=True)
    fichier_pdf = models.FileField(upload_to='biblio/pdf/', blank=True,null=True)
    date_ajout = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_ajout']

    def __str__(self):
        return self.titre 
    
class GenreArticle(models.Model):
    type = models.CharField(max_length=200)
    date_ajout = models.DateTimeField(auto_now=True)
    nom = models.CharField(max_length=100)

    class Meta:
        ordering = ['-date_ajout']

    def __str__(self):
        return self.type 
    
class Article(models.Model):
    titre = models.CharField(max_length=200)
    source = models.CharField(max_length=200)
    contenu = models.TextField()
    image = models.ImageField(upload_to='biblio/images/',max_length=5000,blank=True,null=True)
    genre_article = models.ForeignKey(GenreArticle, related_name='articles', on_delete=models.CASCADE, null=True)
    date_ajout = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_ajout']

    def __str__(self):
        return self.titre 
    
class Podcast(models.Model):
    titre = models.CharField(max_length=200)
    source = models.CharField(max_length=200)
    description = models.TextField()
    genre = models.ForeignKey(Genre, related_name='podcast', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='biblio/images/',max_length=5000,blank=True,null=True)
    fichier_audio= models.FileField(upload_to='biblio/audio/', blank=True,null=True)
    date_ajout = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_ajout']

    def __str__(self):
        return self.titre 


# Modèle Utilisateur personnalisé
class Utilisateur(AbstractUser):
    avatar = models.ImageField(upload_to='biblio/avatars/')
    bio = models.TextField(blank=True)
    
    def __str__(self):
        return self.username

# Modèle de commentaire de base (abstrait)
class CommentaireBase(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    contenu = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        abstract = True
        ordering = ['-date_creation']

# Commentaires spécifiques
class CommentaireLivre(CommentaireBase):
    livre = models.ForeignKey(Livre, on_delete=models.CASCADE, related_name='commentaires')

class CommentairePodcast(CommentaireBase):
    podcast = models.ForeignKey(Podcast, on_delete=models.CASCADE, related_name='commentaires')

# pour le historique
class HistoriqueLecture(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    livre = models.ForeignKey(Livre, on_delete=models.CASCADE)
    date_lecture = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('utilisateur', 'livre')

class HistoriqueAudioLecture(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    podcast = models.ForeignKey(Podcast, on_delete=models.CASCADE)
    date_lecture = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('utilisateur', 'podcast')

class ListeLecture(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    livre = models.ForeignKey(Livre, on_delete=models.CASCADE, null=True, blank=True)
    podcast = models.ForeignKey(Podcast, on_delete=models.CASCADE, null=True, blank=True)
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('utilisateur', 'livre', 'podcast')

    def __str__(self):
        return f"{self.utilisateur.username} - {self.livre or self.podcast}"

class QuestionQuiz(models.Model):
    texte = models.CharField(max_length=500)
    date_ajout = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.texte

class ChoixQuiz(models.Model):
    question = models.ForeignKey(QuestionQuiz, related_name='choix', on_delete=models.CASCADE)
    texte = models.CharField(max_length=255)
    est_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.texte} ({'Correct' if self.est_correct else 'Faux'})"
    
from django.db import models
from django.conf import settings

class UserQuizScore(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    best_score = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.user.username} - {self.best_score}"
    
class ReadingClub(models.Model):
    nom = models.CharField(max_length=200)
    livre = models.ForeignKey('Livre', on_delete=models.CASCADE, related_name='clubs')
    description = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

class ReadingClubMembership(models.Model):
    club = models.ForeignKey(ReadingClub, on_delete=models.CASCADE, related_name='membres')
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date_joined = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('club', 'utilisateur')

class ReadingClubMessage(models.Model):
    club = models.ForeignKey(ReadingClub, on_delete=models.CASCADE, related_name='messages')
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    texte = models.TextField()
    date_envoye = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.auteur.username} ({self.date_envoye}): {self.texte[:30]}"

