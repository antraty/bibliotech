from django.contrib import admin
from .models import Genre, Livre,Article,Podcast,Utilisateur,GenreArticle
from django.contrib.auth.admin import UserAdmin
# Register your models here.
class AdminGenre(admin.ModelAdmin):
    list_display = ('type', 'date_ajout')

class AdminGenreArticle(admin.ModelAdmin):
    list_display = ('type', 'date_ajout')

class AdminLivre(admin.ModelAdmin):
    list_display = ('titre', 'auteur','genre','image','fichier_pdf' ,'date_ajout' )

class AdminArticle(admin.ModelAdmin):
    list_display = ('titre', 'source','image','date_ajout' )

class AdminPodcast(admin.ModelAdmin):
    list_display = ('titre', 'source','genre','image','fichier_audio' ,'date_ajout' )

# Personnaliser l'affichage de l'utilisateur dans l'admin
class UtilisateurAdmin(UserAdmin):
    model = Utilisateur
    list_display = ('username', 'email', 'avatar', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active', 'groups')
    search_fields = ('username', 'email')
    ordering = ('username',)

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Informations personnelles', {'fields': ('email', 'avatar', 'bio')}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'groups', 'user_permissions')}),
        ('Dates importantes', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'avatar', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )

class CommentaireLivreAdmin(admin.ModelAdmin):
    list_display = ('livre', 'utilisateur', 'contenu', 'date_creation')
    list_filter = ('date_creation', 'livre')
    search_fields = ('contenu', 'utilisateur__username', 'livre__titre')

# Admin des commentaires sur podcasts
class CommentairePodcastAdmin(admin.ModelAdmin):
    list_display = ('podcast', 'utilisateur', 'contenu', 'date_creation')
    list_filter = ('date_creation', 'podcast')
    search_fields = ('contenu', 'utilisateur__username', 'podcast__titre')

from django.contrib import admin
from .models import QuestionQuiz, ChoixQuiz

class ChoixQuizInline(admin.TabularInline):
    model = ChoixQuiz
    extra = 2

class QuestionQuizAdmin(admin.ModelAdmin):
    inlines = [ChoixQuizInline]

from django.contrib import admin
from .models import UserQuizScore

admin.site.register(UserQuizScore)
admin.site.register(QuestionQuiz, QuestionQuizAdmin)
admin.site.register(Article,AdminArticle)
admin.site.register(Podcast,AdminPodcast)
admin.site.register(Livre,AdminLivre)
admin.site.register(Genre,AdminGenre)
admin.site.register(Utilisateur)
admin.site.register(GenreArticle,AdminGenreArticle)


from django.contrib import admin
from .models import ReadingClub, ReadingClubMembership, ReadingClubMessage

admin.site.register(ReadingClub)
admin.site.register(ReadingClubMembership)
admin.site.register(ReadingClubMessage)

