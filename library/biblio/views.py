from django.shortcuts import render
from .models import Livre,Article,Podcast,Genre,CommentairePodcast,CommentaireLivre,HistoriqueLecture,HistoriqueAudioLecture,ListeLecture,GenreArticle
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.core.paginator import Paginator
from django.contrib.auth import login
from .forms import InscriptionForm
from itertools import chain
import json
from django.urls import reverse
from django.http import JsonResponse
from .models import Livre
from django.db.models import Q
import random
from django.views.decorators.csrf import csrf_exempt

# Create your views here.
    
#view du page index.html
from itertools import chain

def index(request):
    # Derniers 6 livres (triés par date_ajout ou id décroissant)
    livres = Livre.objects.order_by('-date_ajout')[:6]  # Remplace date_ajout par id si besoin
        # Derniers 6 articles
    articles = Article.objects.order_by('-date_ajout')[:6]  # idem, adapte le champ
    
    # Derniers 6 podcasts audio
    podcasts = Podcast.objects.order_by('-date_ajout')[:6]  # idem
    
    genres = Genre.objects.all()

    # Historique de lecture fusionné (si connecté)
    historiques = []
    if request.user.is_authenticated:
        lectures = HistoriqueLecture.objects.filter(utilisateur=request.user)
        audios = HistoriqueAudioLecture.objects.filter(utilisateur=request.user)
        
        seen_titles = set()
        historiques_fusionnes = []
        for h in sorted(chain(lectures, audios), key=lambda x: x.date_lecture, reverse=True):
            titre = h.livre.titre if hasattr(h, 'livre') else h.podcast.titre
            if titre not in seen_titles:
                historiques_fusionnes.append(h)
                seen_titles.add(titre)
            if len(historiques_fusionnes) == 5:
                break
        historiques = historiques_fusionnes

    return render(request, 'biblio/index.html', {
        'livre_object': livres,
        'article_object': articles,
        'podcast_object': podcasts,
        'genres': genres,
        'historiques': historiques
    })

from django.core.paginator import Paginator
from django.shortcuts import render
from .models import Livre, Genre



#view du page liste.html
from django.shortcuts import render
from django.core.paginator import Paginator
from .models import Livre, Genre

from django.db.models import Q

def liste_livres(request):
    search_query = request.GET.get('q')  # Mot-clé général
    genre_id = request.GET.get('genre')  # Filtre par genre

    livres = Livre.objects.all()

    # Filtre combiné (titre OU auteur)
    if search_query:
        livres = livres.filter(
            Q(titre__icontains=search_query) | 
            Q(auteur__icontains=search_query)  # Champ texte, pas ForeignKey
        )

    # Filtre par genre
    if genre_id:
        livres = livres.filter(genre__id=genre_id)

    # Pagination
    paginator = Paginator(livres, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'biblio/liste.html', {
        'livres': page_obj,
        'genres': Genre.objects.all(),
        'search_query': search_query,
        'selected_genre': genre_id,
    })


#view pour le titre dans liste.html
from django.shortcuts import get_object_or_404

def livres_par_genre(request, genre_id):
    genres = Genre.objects.all()
    genre = get_object_or_404(Genre, id=genre_id)
    livres = Livre.objects.filter(genre=genre)
    return render(request, 'biblio/liste.html', {
        'livres': livres,
        'genres': genres,
        'genre': genre,
        'selected_genre': genre_id,
    })

#view pour la pagination
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from .models import Livre, Genre

def livres_par_genre(request, genre_id=None):
    genre = None
    livres = Livre.objects.all()

    if genre_id:
        genre = get_object_or_404(Genre, id=genre_id)
        livres = livres.filter(genre=genre)

    paginator = Paginator(livres, 8)  # Afficher 8 livres par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'biblio/liste.html', {
        'livres': page_obj,
        'genres': Genre.objects.all(),
        'genre': genre
    })

#url du page lecture_livre.html
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .models import Livre, CommentaireLivre, HistoriqueLecture

@login_required
def detail_livre(request, livre_id):
    livre = get_object_or_404(Livre, id=livre_id)
    livres = Livre.objects.all()
    
    # Gestion des commentaires POST
    if request.method == 'POST':
        CommentaireLivre.objects.create(
            livre=livre,
            utilisateur=request.user,
            contenu=request.POST.get('commentaire')
        )
        return redirect('detail_livre', livre_id=livre.id)
    
    # Historique de lecture
    historique_exist = HistoriqueLecture.objects.filter(utilisateur=request.user, livre=livre).exists()
    if not historique_exist:
        HistoriqueLecture.objects.create(utilisateur=request.user, livre=livre)
        lectures_user = HistoriqueLecture.objects.filter(utilisateur=request.user).order_by('-date_lecture')
        if lectures_user.count() > 10:
            lectures_user[10:].delete()

    # Pagination des commentaires
    commentaires_list = livre.commentaires.all()
    paginator = Paginator(commentaires_list, 5)
    page_number = request.GET.get('page')
    commentaires = paginator.get_page(page_number)

    # ======== Ajout Livres Similaires ========
    # On cherche en priorité 3 livres du même genre (hors livre courant)
    livres_similaires = Livre.objects.filter(genre=livre.genre).exclude(id=livre.id)[:3]
    if livres_similaires.count() < 3:
        nb_to_add = 3 - livres_similaires.count()
        autres = Livre.objects.exclude(id__in=[livre.id] + [l.id for l in livres_similaires])[:nb_to_add]
        livres_similaires = list(livres_similaires) + list(autres)

    return render(request, 'biblio/lecture_livre.html', {
        'livre': livre,
        'livres': livres,
        'commentaires': commentaires,
        'livres_similaires': livres_similaires,
    })
#url du page audio_liste.html
def liste_audio(request):
    audio_list = Podcast.objects.all()
    genres = Genre.objects.all()

    genre_id = request.GET.get('genre')
    if genre_id:
        audio_list = audio_list.filter(genre_id=genre_id)

    query = request.GET.get('q')
    if query:
        audio_list = audio_list.filter(
            Q(titre__icontains=query) | Q(source__icontains=query)
        )

    paginator = Paginator(audio_list, 9)  # 9 audios par page
    page_number = request.GET.get('page')
    audios = paginator.get_page(page_number)

    context = {
        'audio': audios,  # c'est cette variable que ton template appelle
        'genres': genres,
    }
    return render(request, 'biblio/audio_liste.html', context)


#url pour filtrage dans audio_liste.html
def audio_par_genre(request, genre_id):
    genres = Genre.objects.all()
    audio = Podcast.objects.filter(genre_id=genre_id)
    return render(request, 'biblio/audio_liste.html',{
        'genres' : genres,
        'audio' : audio,
        'selected_genre' : genre_id
    })


#url du page lecture_audio.html
@login_required
def detail_audio(request, audio_id):
    audio = get_object_or_404(Podcast, id=audio_id)
    audios = Podcast.objects.all()

    # Récupérer les commentaires liés à ce podcast
    commentaires_list = audio.commentaires.all()

    # Pagination — 5 commentaires par page
    paginator = Paginator(commentaires_list, 5)
    page_number = request.GET.get('page')
    commentaires = paginator.get_page(page_number)

    # Vérifie d'abord si ce podcast est déjà dans l'historique de l'utilisateur
    historique_exist = HistoriqueAudioLecture.objects.filter(utilisateur=request.user, podcast=audio).exists()

    if not historique_exist:
        HistoriqueAudioLecture.objects.create(utilisateur=request.user, podcast=audio)

        # historiquee les plus anciens pour garder seulement les 10 derniers
        audios_user = HistoriqueAudioLecture.objects.filter(utilisateur=request.user).order_by('-date_lecture')
        if audios_user.count() > 10:
            audios_user[10:].delete()

    # Gestion des commentaires
    if request.method == 'POST':
        CommentairePodcast.objects.create(
            podcast=audio,
            utilisateur=request.user,
            contenu=request.POST.get('commentaire')
        )
        return redirect('detail_audio', audio_id=audio.id)

    return render(request, 'biblio/lecture_audio.html', {
        'audio': audio,
        'audios': audios,
        'commentaires': commentaires
    })
#url du page lecture_audio.html
@login_required
def detail_audio(request, audio_id):
    audio = get_object_or_404(Podcast, id=audio_id)
    audios = Podcast.objects.all()

    # Récupérer les commentaires liés à ce podcast
    commentaires_list = audio.commentaires.all()

    # Pagination — 5 commentaires par page
    paginator = Paginator(commentaires_list, 5)
    page_number = request.GET.get('page')
    commentaires = paginator.get_page(page_number)

    # Vérifie d'abord si ce podcast est déjà dans l'historique de l'utilisateur
    historique_exist = HistoriqueAudioLecture.objects.filter(utilisateur=request.user, podcast=audio).exists()
    if not historique_exist:
        HistoriqueAudioLecture.objects.create(utilisateur=request.user, podcast=audio)
        audios_user = HistoriqueAudioLecture.objects.filter(utilisateur=request.user).order_by('-date_lecture')
        if audios_user.count() > 10:
            audios_user[10:].delete()

    # Podcasts similaires : même genre, exclure podcast courant, compléter avec d'autres si moins de 3
    podcasts_similaires = Podcast.objects.filter(genre=audio.genre).exclude(id=audio.id)[:3]
    if podcasts_similaires.count() < 3:
        nb_to_add = 3 - podcasts_similaires.count()
        autres = Podcast.objects.exclude(id__in=[audio.id] + [p.id for p in podcasts_similaires])[:nb_to_add]
        podcasts_similaires = list(podcasts_similaires) + list(autres)

    return render(request, 'biblio/lecture_audio.html', {
        'audio': audio,
        'audios': audios,
        'commentaires': commentaires,
        'podcasts_similaires': podcasts_similaires,
    })

def inscription(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = InscriptionForm()
    return render(request, 'biblio/inscription.html', {'form': form})

@login_required
def profil(request):
    return render(request, 'biblio/profil.html')


def historique_lectures(request):
    if not request.user.is_authenticated:
        return redirect('connexion')

    livres_hist = HistoriqueLecture.objects.filter(utilisateur=request.user).order_by('-date_lecture')[:10]
    audios_hist = HistoriqueAudioLecture.objects.filter(utilisateur=request.user).order_by('-date_lecture')[:10]


    return render(request, 'biblio/historique.html', {
        'livres_hist': livres_hist,
        'audios_hist': audios_hist
    })

from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import HistoriqueLecture, HistoriqueAudioLecture

@login_required
def supprimer_historique_livre(request, pk):
    if request.method == 'POST':
        historique = get_object_or_404(HistoriqueLecture, pk=pk, utilisateur=request.user)
        historique.delete()
    return redirect('historique_lectures')

@login_required
def supprimer_historique_audio(request, pk):
    if request.method == 'POST':
        historique = get_object_or_404(HistoriqueAudioLecture, pk=pk, utilisateur=request.user)
        historique.delete()
    return redirect('historique_lectures')

@login_required
def lire_livre(request, livre_id):
    livre = get_object_or_404(Livre, id=livre_id)

    # Vérifie si l'historique existe déjà
    if not HistoriqueLecture.objects.filter(utilisateur=request.user, livre=livre).exists():
        HistoriqueLecture.objects.create(utilisateur=request.user, livre=livre)

    # Redirection vers le PDF
    return redirect(livre.fichier_pdf.url)

@login_required
def ecouter_audio(request, audio_id):
    audio = get_object_or_404(Podcast, id=audio_id)
    if not HistoriqueAudioLecture.objects.filter(utilisateur=request.user, podcast=audio).exists():
        HistoriqueAudioLecture.objects.create(utilisateur=request.user, podcast=audio)
    return redirect(audio.fichier_audio.url)

@login_required
def historique_lectures(request):
    livres = HistoriqueLecture.objects.filter(utilisateur=request.user).order_by('-date_lecture')[:10]
    audios = HistoriqueAudioLecture.objects.filter(utilisateur=request.user).order_by('-date_lecture')[:10]
    return render(request, 'biblio/historique.html', {
        'livres': livres,
        'audios': audios
    })

@login_required
def home(request):
    livres = Livre.objects.all()
    podcasts = Podcast.objects.all()

    historiques_livres = HistoriqueLecture.objects.filter(utilisateur=request.user)
    historiques_audios = HistoriqueAudioLecture.objects.filter(utilisateur=request.user)

    # Fusionner les deux historiques
    historiques = sorted(
        chain(historiques_livres, historiques_audios),
        key=lambda instance: instance.date_lecture,
        reverse=True
    )[:6]  # Limiter à 6

    return render(request, 'biblio/index.html', {
        'livre_object': livres,
        'podcast_object': podcasts,
        'historiques': historiques,
    })

@login_required
def ajouter_a_liste_lecture_livre(request, livre_id):
    livre = get_object_or_404(Livre, id=livre_id)
    ListeLecture.objects.get_or_create(utilisateur=request.user, livre=livre)
    return redirect('detail_livre', livre_id=livre_id)

@login_required
def ajouter_a_liste_lecture_audio(request, audio_id):
    audio = get_object_or_404(Podcast, id=audio_id)
    ListeLecture.objects.get_or_create(utilisateur=request.user, podcast=audio)
    return redirect('detail_audio', audio_id=audio_id)

@login_required
def liste_lecture(request):
    livres = ListeLecture.objects.filter(utilisateur=request.user, livre__isnull=False)
    audios = ListeLecture.objects.filter(utilisateur=request.user, podcast__isnull=False)
    return render(request, 'biblio/liste_lecture.html', {
        'livres': livres,
        'audios': audios
    })
    

@login_required
def retirer_livre_liste(request, lecture_id):
    lecture = get_object_or_404(ListeLecture, id=lecture_id, utilisateur=request.user)
    lecture.delete()
    return redirect('liste_lecture')

@login_required
def retirer_audio_liste(request, lecture_id):
    lecture = get_object_or_404(ListeLecture, id=lecture_id, utilisateur=request.user)
    lecture.delete()
    return redirect('liste_lecture')


@login_required
def lire_audio(request, audio_id):
    audio = get_object_or_404(Podcast, id=audio_id)
    return render(request, 'biblio/lecture_mp3.html', {'audio': audio})


@login_required
def lire_pdf(request, livre_id):
    livre = get_object_or_404(Livre, id=livre_id)
    return render(request, 'biblio/lecture_pdf.html', {'livre': livre})


def biblio_talk(request):
    # Affiche la page HTML du chat
    return render(request, 'biblio/biblio_talk.html')

import json
import random
from django.urls import reverse
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
from spellchecker import SpellChecker
from fuzzywuzzy import process
from .models import Livre, Podcast, Article, Genre

from django.core.cache import cache

FAQ = {
    "horaires": "Notre bibliothèque est ouverte du lundi au samedi de 9h à 18h.",
    "emprunter": "Pour emprunter un livre, connecte-toi puis clique sur 'Emprunter' sur la fiche du livre.",
    "retour": "Pour rendre un livre, rends-toi à l'accueil ou utilise la boîte de retour à l'entrée.",
    "compte": "Pour consulter votre compte, cliquez sur votre nom en haut à droite après connexion.",
    "quiz": "Tu peux accéder au quiz depuis le menu principal pour tester tes connaissances littéraires !",
}

BLAGUES = [
    "Pourquoi les livres détestent l'humidité ? Parce qu'ils prennent de l’eau de page !",
    "Que dit un livre à un lecteur pressé ? Prends ton temps, j’ai tout mon temps !",
    "Pourquoi les bibliothécaires aiment-ils le silence ? Parce que ça leur donne matière à réflexion !",
]

@csrf_exempt
def biblio_talk_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    data = json.loads(request.body)
    message = data.get('message', '').strip()
    message_lower = message.lower()
    user_id = request.user.id if getattr(request, "user", None) and request.user.is_authenticated else request.session.session_key

    # Correction orthographique légère (corrige bug None)
    spell = SpellChecker(language='fr')
    words = message_lower.split()
    corrected = [
        (spell.correction(w) if w not in spell else w) or ""  # None => ""
        for w in words
    ]
    message_corr = " ".join(corrected)

    # --- FAQ ---
    for keyword, answer in FAQ.items():
        if keyword in message_corr:
            return JsonResponse({'reponse': answer})

    # --- Blagues ---
    if "blague" in message_corr or "rigole" in message_corr:
        return JsonResponse({'reponse': random.choice(BLAGUES)})

    # --- Suggestions de livre à chaque mot-clé "suggère", "suggestion", etc ---
    suggestion_keywords = [
        "suggère", "suggestion", "propose", "idée", "recommande", "conseil", 
        "me conseilles", "donne-moi", "reco", "montre-moi", "autre suggestion",
        "recommander", "conseilles", "surprends-moi", "je ne sais pas quoi lire"
    ]
    if any(x in message_corr for x in suggestion_keywords):
        suggestion = Livre.objects.order_by('?').first()
        if suggestion:
            url = reverse('detail_livre', kwargs={'livre_id': suggestion.id})
            cache.set(f"last_suggestion_{user_id}", ("livre", suggestion.id), 60*10)
            return JsonResponse({'reponse': f"Voici une suggestion de livre :<br><strong>{suggestion.titre}</strong> par {suggestion.auteur}<br>{suggestion.description}<br><a href='{url}'>👉 Lire ce livre</a>"})
        else:
            return JsonResponse({'reponse': "Aucun livre à suggérer pour le moment."})

    # --- Réponses contextuelles (autre suggestion sur le même thème) ---
    if "autre" in message_corr or "encore" in message_corr or "un autre" in message_corr or "montre-moi un autre" in message_corr:
        last = cache.get(f"last_suggestion_{user_id}")
        if last:
            typ, last_id = last
            if typ == "livre":
                books = Livre.objects.exclude(id=last_id)
                if books.exists():
                    suggestion = books.order_by('?').first()
                    url = reverse('detail_livre', kwargs={'livre_id': suggestion.id})
                    cache.set(f"last_suggestion_{user_id}", ("livre", suggestion.id), 60*10)
                    return JsonResponse({'reponse': f"Voici un autre livre :<br><strong>{suggestion.titre}</strong> par {suggestion.auteur}<br>{suggestion.description}<br><a href='{url}'>👉 Lire ce livre</a>"})
        else:
            return JsonResponse({'reponse': "Je n'ai pas encore fait de suggestion. Demande-moi une recommandation d'abord !"})

    # --- Expressions naturelles ---
    if any(p in message_lower for p in ["ça va", "ca va", "comment tu vas", "tu vas bien", "comment vas-tu"]):
        return JsonResponse({'reponse': "Je vais bien, merci 😊 Et toi ? Que veux-tu savoir sur la bibliothèque ?"})
    if any(p in message_lower for p in ["merci", "merci beaucoup", "thx", "thanks"]):
        return JsonResponse({'reponse': "Avec plaisir ! N’hésite pas si tu as d’autres questions."})
    if any(p in message_lower for p in ["qui es-tu", "tu es qui", "présente toi", "t’es qui"]):
        return JsonResponse({'reponse': "Je suis Biblio Talk 🤖, ton assistant pour explorer livres et podcasts de la bibliothèque."})
    if any(greet in message_lower for greet in ["bonjour", "salut", "coucou", "bonsoir", "hello", "hey", "cc", "bjr", "slt"]):
        return JsonResponse({'reponse': "Bonjour ! Je suis Biblio Talk 🤖. Pose-moi une question sur un livre, un auteur, un genre ou demande-moi ce que tu veux !"})
    if any(bye in message_lower for bye in ["au revoir", "bye", "bye bye", "A bientôt", "see you", "à la prochaine"]):
        return JsonResponse({'reponse': "Au revoir, à la prochaine si tu veux encore poser des questions sur un livre ou auteur !"})

    # --- Recherche de genres disponibles ---
    if "genre" in message_corr:
        genres_livres = list(Livre.objects.values_list('genre__type', flat=True))
        genres_podcasts = list(Podcast.objects.values_list('genre__type', flat=True))
        genres = set(genres_livres + genres_podcasts)
        genre_list = ", ".join(sorted(g for g in genres if g))
        reponse = f"Voici les genres disponibles 📚 : {genre_list}" if genre_list else "Aucun genre disponible pour le moment."
        return JsonResponse({'reponse': reponse})

    # --- Recherche d'auteur naturel ---
    if "qui a écrit" in message_corr:
        titre = message_corr.split("qui a écrit", 1)[-1].strip()
        livre = Livre.objects.filter(titre__icontains=titre).first()
        if livre:
            return JsonResponse({'reponse': f"{livre.titre} a été écrit par {livre.auteur}."})
        podcast = Podcast.objects.filter(titre__icontains=titre).first()
        if podcast:
            return JsonResponse({'reponse': f"Le podcast {podcast.titre} a été réalisé par {podcast.source}."})
        # Suggérer d'autres livres si rien trouvé
        suggestions = list(Livre.objects.order_by('?')[:3])
        if suggestions:
            suggestion_list = "".join(
                f"<li><strong>{s.titre}</strong> par {s.auteur} – <a href='{reverse('detail_livre', kwargs={'livre_id': s.id})}'>Voir</a></li>"
                for s in suggestions
            )
            return JsonResponse({
                'reponse': f"Je ne trouve pas ce livre dans la bibliothèque...<br>Mais voici d'autres livres à découvrir :<ul>{suggestion_list}</ul>"
            })
        else:
            return JsonResponse({'reponse': "Je ne trouve pas ce livre dans la bibliothèque et je n'ai pas d'autre suggestion en ce moment."})

    # --- Recherche fuzzy floue sur livres et podcasts, auteurs/sources ---
    titres_livres = list(Livre.objects.values_list('titre', flat=True))
    titres_podcasts = list(Podcast.objects.values_list('titre', flat=True))
    auteurs_livres = list(Livre.objects.values_list('auteur', flat=True))
    sources_podcasts = list(Podcast.objects.values_list('source', flat=True))

    # Recherche fuzzy sur titres
    best_livre, score_livre = process.extractOne(message, titres_livres) if titres_livres else (None, 0)
    best_podcast, score_podcast = process.extractOne(message, titres_podcasts) if titres_podcasts else (None, 0)

    # Recherche fuzzy sur auteurs/sources
    best_auteur_livre, score_auteur_livre = process.extractOne(message, auteurs_livres) if auteurs_livres else (None, 0)
    best_source_podcast, score_source_podcast = process.extractOne(message, sources_podcasts) if sources_podcasts else (None, 0)

    seuil = 75

    if score_livre > seuil:
        livre = Livre.objects.filter(titre=best_livre).first()
        url = reverse('detail_livre', kwargs={'livre_id': livre.id})
        cache.set(f"last_suggestion_{user_id}", ("livre", livre.id), 60*10)
        return JsonResponse({'reponse': f"Tu cherches ce livre ?<br><strong>{livre.titre}</strong> par {livre.auteur}<br>{livre.description}<br><a href='{url}'>👉 Détails</a>"})
    if score_podcast > seuil:
        podcast = Podcast.objects.filter(titre=best_podcast).first()
        url = reverse('detail_audio', kwargs={'audio_id': podcast.id})
        cache.set(f"last_suggestion_{user_id}", ("podcast", podcast.id), 60*10)
        return JsonResponse({'reponse': f"Tu cherches ce podcast ?<br><strong>{podcast.titre}</strong> (source : {podcast.source})<br>{podcast.description}<br><a href='{url}'>👉 Détails</a>"})

    # Recherche fuzzy sur auteurs et sources
    if score_auteur_livre > seuil:
        livres = Livre.objects.filter(auteur=best_auteur_livre)
        links = "<br>".join([f"<strong>{l.titre}</strong> : <a href='{reverse('detail_livre', kwargs={'livre_id': l.id})}'>👉 Détails</a>" for l in livres[:3]])
        cache.set(f"last_suggestion_{user_id}", ("livre", livres.first().id), 60*10)
        return JsonResponse({'reponse': f"Voici quelques livres de {best_auteur_livre} :<br>{links}"})
    if score_source_podcast > seuil:
        podcasts = Podcast.objects.filter(source=best_source_podcast)
        links = "<br>".join([f"<strong>{p.titre}</strong> : <a href='{reverse('detail_audio', kwargs={'audio_id': p.id})}'>👉 Détails</a>" for p in podcasts[:3]])
        cache.set(f"last_suggestion_{user_id}", ("podcast", podcasts.first().id), 60*10)
        return JsonResponse({'reponse': f"Voici quelques podcasts réalisés par {best_source_podcast} :<br>{links}"})

    # Recherche textuelle classique sur livres et podcasts (LIMITÉE !)
    results = []
    MAX_RESULTS = 1  # Limite le nombre de résultats affichés

    livres = Livre.objects.filter(
        Q(titre__icontains=message_corr) |
        Q(description__icontains=message_corr) |
        Q(auteur__icontains=message_corr) |
        Q(genre__type__icontains=message_corr)
    )
    if livres.exists():
        for l in livres[:MAX_RESULTS]:
            url = reverse('detail_livre', kwargs={'livre_id': l.id})
            results.append(f"<strong>Livre</strong> : {l.titre} par {l.auteur}<br>{l.description}<br><a href='{url}'>👉 Détails</a>")
        if livres.count() > MAX_RESULTS:
            results.append(f"...et {livres.count() - MAX_RESULTS} autre(s) résultat(s) non affiché(s).")

    podcasts = Podcast.objects.filter(
        Q(titre__icontains=message_corr) |
        Q(description__icontains=message_corr) |
        Q(source__icontains=message_corr) |
        Q(genre__type__icontains=message_corr)
    )
    if podcasts.exists():
        for p in podcasts[:MAX_RESULTS]:
            url = reverse('detail_audio', kwargs={'audio_id': p.id})
            results.append(f"<strong>Podcast</strong> : {p.titre} (source : {p.source})<br>{p.description}<br><a href='{url}'>👉 Détails</a>")
        if podcasts.count() > MAX_RESULTS:
            results.append(f"...et {podcasts.count() - MAX_RESULTS} autre(s) podcast(s) non affiché(s).")

    if results:
        reponse = "Voici quelques résultats trouvés :<br>" + "<hr>".join(results)
        return JsonResponse({'reponse': reponse})

    # Si rien trouvé, propose une reco au hasard
    suggestion = Livre.objects.order_by('?').first()
    if suggestion:
        url = reverse('detail_livre', kwargs={'livre_id': suggestion.id})
        cache.set(f"last_suggestion_{user_id}", ("livre", suggestion.id), 60*10)
        return JsonResponse({'reponse': f"Je n'ai rien trouvé sur ce thème, mais découvre ce livre : <strong>{suggestion.titre}</strong> par {suggestion.auteur}.<br>{suggestion.description}<br><a href='{url}'>👉 Lire ce livre</a>"})
    else:
        return JsonResponse({'reponse': "Aucun livre disponible pour le moment."})
    

@login_required
def article_object(request):
    articles = Article.objects.all() 
    return render(request, 'biblio/article/article.html', {
        'articles': articles
    })


@login_required
def filtrer_articles(request):
    genre_id = request.GET.get('genre')
    query = request.GET.get('q')

    articles = Article.objects.all()

    if genre_id:
        articles = articles.filter(genre__id=genre_id)
    
    if query:
        articles = articles.filter(
            Q(titre__icontains=query) |
            Q(contenu__icontains=query) |
            Q(source__icontains=query)
        )

    genres = Genre.objects.all()

    return render(request, 'biblio/article/article.html', {
        'articles': articles,
        'genres': genres,
    })




@login_required
def article_views(request):
    genre_id = request.GET.get('genre')
    query = request.GET.get('q')
    
    articles = Article.objects.all()

    if genre_id:
        articles = articles.filter(genre_id=genre_id)
    
    if query:
        articles = articles.filter(
            titre__icontains=query
        ) | articles.filter(
            contenu__icontains=query
        ) | articles.filter(
            source__icontains=query
        )

    genres = Genre.objects.all()
    return render(request, 'biblio/article/article.html', {'articles': articles, 'genres': genres})


@login_required
def liste_article(request):
    genres = GenreArticle.objects.all()
    articles = Article.objects.all()

    # Récupération des paramètres GET
    genre_id = request.GET.get('genre')
    query = request.GET.get('q')

    # Filtrage par genre si précisé
    if genre_id:
        articles = articles.filter(genre_article_id=genre_id)

    # Filtrage par mot-clé si précisé
    if query:
        articles = articles.filter(
            Q(titre__icontains=query) |
            Q(contenu__icontains=query) |
            Q(source__icontains=query)
        )

    # Pagination APRES les filtres
    paginator = Paginator(articles, 4)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'biblio/article/article.html', {
        'articles': page_obj,  # Utilisez page_obj au lieu de articles
        'genres': genres,
        'selected_genre': genre_id,
        'query': query,
    })


def article_par_genre(request, genre_id):
    genres = GenreArticle.objects.all()
    articles = Article.objects.filter(genre_article_id=genre_id)
    return render(request, 'biblio/article/article.html', {
        'genres': genres,
        'articles': articles,
        'selected_genre': genre_id
    })

def article_par_genre(request, genre_id):
    genres = GenreArticle.objects.all()
    articles = Article.objects.filter(genre_article_id=genre_id)
    return render(request, 'biblio/article/article.html', {
        'genres': genres,
        'articles': articles,
        'selected_genre': genre_id
    })


def filtrer_articles(request):
    genre_id = request.GET.get('genre')
    query = request.GET.get('q')

    articles = Article.objects.all()

    if genre_id:
        articles = articles.filter(genre_article_id=genre_id)
    
    if query:
        articles = articles.filter(
            Q(titre__icontains=query) |
            Q(contenu__icontains=query) |
            Q(source__icontains=query)
        )

    genres = GenreArticle.objects.all()

    return render(request, 'biblio/article/article.html', {
        'articles': articles,
        'genres': genres,
        'selected_genre': genre_id,
        'query': query,
    })

from django.utils.html import strip_tags
def detail_article(request, article_id):
    # Récupérer l'article demandé
    genres = GenreArticle.objects.all()
    article = get_object_or_404(Article, pk=article_id)
    
    # Récupérer d'autres articles à découvrir (exclut celui affiché)
    articles_similaires = Article.objects.exclude(pk=article_id)[:5]  # Limite à 5 par exemple

    # Calculer l'extrait (50% du texte sans HTML)
    contenu_texte = strip_tags(article.contenu)
    cutoff = len(contenu_texte) // 2
    extrait = contenu_texte[:cutoff].rstrip() + "..."

    # Envoyer les deux au template
    return render(request, 'biblio/detail_article.html', {
        'articles': article,
        'articles_similaires': articles_similaires,
        'genres': genres,
        'extrait_article': extrait,
    })
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from .models import Livre  # Remplacez par votre modèle

def download_file(request, livre_id):
    livre = get_object_or_404(Livre, pk=livre_id)
    file_path = livre.fichier_pdf.path  # Chemin absolu du fichier
    return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=livre.fichier_pdf.name)


import random
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import QuestionQuiz, UserQuizScore

@login_required
def quiz(request):
    # Récupère ou crée le score de cet utilisateur
    user_score_obj, _ = UserQuizScore.objects.get_or_create(user=request.user)
    best_score = user_score_obj.best_score

    # Gestion du "Recommencer" (POST avec bouton recommencer ou GET initial)
    if request.method == "GET" or (request.method == "POST" and "restart" in request.POST):
        all_ids = list(QuestionQuiz.objects.values_list('id', flat=True))
        selected_ids = all_ids if len(all_ids) <= 15 else random.sample(all_ids, 15)
        questions = QuestionQuiz.objects.filter(id__in=selected_ids).prefetch_related('choix').order_by('?')
        request.session["current_quiz_ids"] = selected_ids
        context = {
            "questions": questions,
            "correction": False,
            "question_ids": ",".join(str(q.id) for q in questions),
            "show_score_modal": False,
            "best_score": best_score,
            "all_user_scores": UserQuizScore.objects.select_related('user').order_by('-best_score', 'user__username'),
        }
        return render(request, "biblio/quiz.html", context)

    # POST pour soumission ou voir correction
    question_ids = request.session.get("current_quiz_ids", [])
    questions = QuestionQuiz.objects.filter(id__in=question_ids).prefetch_related('choix')
    user_answers = {}
    score = 0
    total = len(question_ids)
    for q in questions:
        selected = request.POST.get(f'q{q.id}')
        try:
            selected_id = int(selected)
            user_answers[q.id] = selected_id
            correct = q.choix.filter(id=selected_id, est_correct=True).exists()
            if correct:
                score += 1
        except (TypeError, ValueError):
            # Pas de réponse ou réponse invalide, on ne fait rien
            continue

    # Met à jour le meilleur score utilisateur si battu
    if score > best_score:
        user_score_obj.best_score = score
        user_score_obj.save()
        best_score = score

    show_correction = "show_correction" in request.POST

    context = {
        "questions": questions,
        "user_answers": user_answers,
        "score": score,
        "total": total,
        "correction": show_correction,
        "question_ids": ",".join(str(q.id) for q in questions),
        "show_score_modal": not show_correction,
        "best_score": best_score,
        "all_user_scores": UserQuizScore.objects.select_related('user').order_by('-best_score', 'user__username'),
    }
    return render(request, "biblio/quiz.html", context)


from django.shortcuts import render
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

def faire_un_don(request):
    """
    Vue pour la page de don dynamique et interactive.
    Si POST AJAX : retourne un JSON "ok: true" après traitement.
    Sinon : affiche la page.
    """
    if request.method == "POST":
        nom = request.POST.get("nom", "")
        email = request.POST.get("email", "")
        montant = request.POST.get("montant", "")
        mode = request.POST.get("mode", "")
        message = request.POST.get("message", "")

        # Envoie mail à l'équipe (ou enregistre le don en base si tu veux)
        try:
            send_mail(
                subject=f"[Don] {nom} ({mode})",
                message=(
                    f"Nom/Organisation : {nom}\n"
                    f"Email : {email}\n"
                    f"Montant : {montant} Ar\n"
                    f"Mode : {mode}\n"
                    f"Message : {message}"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.DEFAULT_FROM_EMAIL],
                fail_silently=True,
            )
        except Exception:
            pass  # tu peux logger si besoin

        return JsonResponse({'ok': True})

    return render(request, "biblio/don.html")

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import ReadingClub, ReadingClubMembership, ReadingClubMessage
from django.utils import timezone

@login_required
def club_message_view(request, club_id):
    club = get_object_or_404(ReadingClub, id=club_id)
    membres = club.membres.all()
    # S'assurer que l'utilisateur est membre, sinon l'ajouter
    if not membres.filter(utilisateur=request.user).exists():
        ReadingClubMembership.objects.create(club=club, utilisateur=request.user)
    return render(request, 'biblio/club_message.html', {
        'club': club,
        'membres': membres,
    })

@login_required
def api_club_messages(request, club_id):
    club = get_object_or_404(ReadingClub, id=club_id)
    messages = club.messages.select_related('auteur').order_by('date_envoye')
    data = [
        {
            "id": msg.id,
            "auteur": msg.auteur.username,
            "avatar": msg.auteur.avatar.url if msg.auteur.avatar else "",
            "texte": msg.texte,
            "date": msg.date_envoye.strftime("%d/%m %H:%M"),
            "is_me": msg.auteur_id == request.user.id,
        }
        for msg in messages
    ]
    return JsonResponse({"messages": data})

@require_POST
@login_required
def api_send_club_message(request, club_id):
    club = get_object_or_404(ReadingClub, id=club_id)
    texte = request.POST.get("texte")
    if texte:
        msg = ReadingClubMessage.objects.create(
            club=club, auteur=request.user, texte=texte, date_envoye=timezone.now()
        )
        return JsonResponse({
            "id": msg.id,
            "auteur": msg.auteur.username,
            "avatar": msg.auteur.avatar.url if msg.auteur.avatar else "",
            "texte": msg.texte,
            "date": msg.date_envoye.strftime("%d/%m %H:%M"),
            "is_me": True,
        })
    return JsonResponse({"error": "Message vide"}, status=400)

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import ReadingClub, ReadingClubMembership

@login_required
def mes_clubs(request):
    clubs = ReadingClub.objects.filter(membres__utilisateur=request.user)
    return render(request, "biblio/mes_clubs.html", {"clubs": clubs})

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from .models import ReadingClub, ReadingClubMembership

@login_required
def quitter_club(request, club_id):
    club = get_object_or_404(ReadingClub, id=club_id)
    membership = ReadingClubMembership.objects.filter(club=club, utilisateur=request.user).first()
    if membership:
        membership.delete()
    # Redirige vers la liste des clubs ou où tu veux
    return redirect('mes_clubs')