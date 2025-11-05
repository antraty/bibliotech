from django.urls import path
from biblio.views import index, liste_livres,livres_par_genre,detail_livre,liste_audio,audio_par_genre,detail_audio,mes_clubs
from django.contrib.auth import views as auth_views
from . import views
from django.urls import path
from .views import download_file
from .views import quiz

urlpatterns = [
    path('', index, name='home'),
    path('livres/', liste_livres, name='liste_livres'),
    path('livres/genre/<int:genre_id>/', livres_par_genre, name='livres_par_genre'),
    path('livre/<int:livre_id>/', detail_livre, name='detail_livre'),
    path('audio/', liste_audio, name='liste_audio'),
    path('audio/genre/<int:genre_id>/', audio_par_genre, name='audio_par_genre'),
    path('audio/<int:audio_id>/', detail_audio, name='detail_audio'),
    path('inscription/', views.inscription, name='inscription'),
    path('connexion/', auth_views.LoginView.as_view(template_name='biblio/connexion.html'), name='connexion'),
    path('deconnexion/', auth_views.LogoutView.as_view(), name='deconnexion'),
    path('profil/', views.profil, name='profil'),
    path('historique/', views.historique_lectures, name='historique_lectures'),
    path('lire-livre/<int:livre_id>/', views.lire_livre, name='lire_livre'),
    path('ecouter-audio/<int:audio_id>/', views.ecouter_audio, name='ecouter_audio'),
    path('ajouter-liste-livre/<int:livre_id>/', views.ajouter_a_liste_lecture_livre, name='ajouter_liste_livre'),
    path('ajouter-liste-audio/<int:audio_id>/', views.ajouter_a_liste_lecture_audio, name='ajouter_liste_audio'),
    path('liste-lecture/', views.liste_lecture, name='liste_lecture'),
    path('retirer-liste-livre/<int:lecture_id>/', views.retirer_livre_liste, name='retirer_liste_livre'),
    path('retirer-liste-audio/<int:lecture_id>/', views.retirer_audio_liste, name='retirer_liste_audio'),
    path('lire-audio/<int:audio_id>/', views.lire_audio, name='lire_audio'),
    path('lire-pdf/<int:livre_id>/', views.lire_pdf, name='lire_pdf'),
    path('biblio-talk/', views.biblio_talk, name='biblio_talk'),
    path('biblio-talk/api/', views.biblio_talk_api, name='biblio_talk_api'),
    path('articles/', views.liste_article, name='liste_article'),
    path('articles/genre/<int:genre_id>/', views.article_par_genre, name='article_par_genre'),
    path('articles/filtrer/', views.filtrer_articles, name='filtrer_articles'),
    path('article/<int:article_id>/', views.detail_article, name='detail_article'),
    path('download/<int:livre_id>/', download_file, name='download_file'),
    path('livres/', views.livres_par_genre, name='liste_livres'),
    path('livres/genre/<int:genre_id>/', views.livres_par_genre, name='livres_par_genre'),
    path('historique/supprimer/livre/<int:pk>/', views.supprimer_historique_livre, name='supprimer_historique_livre'),
    path('historique/supprimer/audio/<int:pk>/', views.supprimer_historique_audio, name='supprimer_historique_audio'),
    path('quiz/', quiz, name='quiz'),
    path('don/', views.faire_un_don, name='faire_un_don'),
    path('club/<int:club_id>/messages/', views.club_message_view, name='club_message'),
    path('club/<int:club_id>/api/messages/', views.api_club_messages, name='api_club_messages'),
    path('club/<int:club_id>/api/send/', views.api_send_club_message, name='api_send_club_message'),
    path("mes-clubs/", mes_clubs, name="mes_clubs"),
    path('club/<int:club_id>/quitter/', views.quitter_club, name='quitter_club'),
]








