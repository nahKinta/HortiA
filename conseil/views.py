from django.shortcuts import render,redirect,get_object_or_404
from django.http import JsonResponse
from django.http import StreamingHttpResponse
from django.views.decorators.http import require_POST
from .services import demander_conseil_public_stream
from .services import demander_conseil
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from . form import InscriptionForm, PreferencesForm
from conseil.models import Profil
from conseil.models import Consultation
from conseil.models import Conversation
import requests
import json
from django.contrib.auth.models import User
from django.utils import timezone
from itertools import groupby
from datetime import timedelta
from django.utils.formats import date_format

profiles_valides ={
    'consommateur':'Consommateur',
    'restaurant':'Restaurant',
    'hotel':'Hôtel',
    'grossiste':'Grossiste'
}
produits_disponible=[
    'mangue',
    'bissap',
    'banane',
    'baobab',
    'citron',
    'agrume',
    'anacarde',
    'curcuma',
    'jujube',
    'melon',
    'menthe',
    'jujube',
    'moringa',
    'orange',
    'pasteque',
    'patate douce',
    'piment',
    'tomate',
    'tamarin',
    'zaban',
]

# page index
def accueil(request):
    contexte={
        'question':'',
        'produit_selectionne':'',
        'resultat':None,
        'erreur':None,
        'produits':produits_disponible
    }
    if request.method =='POST':
        question = request.POST.get('question', '').strip()
        produit = request.POST.get('produit', '').strip()
        contexte['question'] = question
        contexte['produit_selectionne']= produit
        if produit not in produits_disponible:
            contexte['erreur'] = 'Selectionne un produit valide'
        elif not question:
            contexte['erreur'] = 'Veuillez saisir votre question'
        else:
            try:
                resultat = demander_conseil(question=question, produit=produit)
                contexte['resultat'] = resultat
            except requests.RequestException:
                contexte['erreur'] = 'Service de conseil momentanement indisponible.'           
    return render(request,'conseil/accueil.html', contexte)

# page index de test pour le streaming
@require_POST
def conseil_public_stream(request):
    question = request.POST.get('question', '').strip()
    produit = request.POST.get('produit', '').strip()
    # validation donnees
    if produit not in produits_disponible:
        return JsonResponse({'erreur':'Selectionne un produit valide'}, status=400)
    if not question:
        return JsonResponse({'erreur':'Veuillez saisir votre question'}, status=400)
    # connexion a fastapi
    try:
        reponse_api = demander_conseil_public_stream(question = question, produit = produit)
    except requests.RequestException as e:
        print(f"Erreur lors de la connexion à l'API: {e}")
        return JsonResponse({'erreur':'Service de conseil momentanement indisponible.'}, status=503)
    # relaie des fragments vers le navigateur
    def generer_flux_django():
        try:
            for ligne in reponse_api.iter_lines(chunk_size=1, decode_unicode=False):
                    yield ligne + b'\n'
        except requests.RequestException as e:
            print(f"Erreur pendant le streaming: {e}")
            erreur={
                'type':'error',
                'message':'La connexion au service de conseil a échoué.'
            }
            yield(f"data: {json.dumps(erreur, ensure_ascii=False)}\n\n".encode('utf-8'))
        finally:
            reponse_api.close()
    response = StreamingHttpResponse(generer_flux_django(), content_type='text/event-stream; charset=utf-8')
    response['Cache-Control'] = 'no-cache'
    response['X-Accel-Buffering'] = 'no'    
    return response

# MaliMonde
def mali_monde(request):
    return render(request, 'conseil/malimonde.html')

# Savoir faire
def inspiration(request):
    return render(request, 'conseil/inspiration.html')

# page inscription
def inscription(request):
    profil = request.GET.get('profil')
    if profil not in profiles_valides:
        return redirect('conseil:accueil')
    if request.method == 'POST':
        form = InscriptionForm(request.POST, profil=profil)
        if form.is_valid():
            user = form.save()
            # connexion automatique apres inscription
            login(request, user)
            return redirect('conseil:dashboard')
    else:
        form = InscriptionForm(profil= profil)
    contexte = {
        'form': form,
        'profil': profil,
        'nom_profil':profiles_valides[profil],
    }
    return render(request, 'conseil/inscription.html', contexte)

# Connexion
def connexion(request):
    if request.user.is_authenticated:
        return redirect('conseil:dashboard')
    profil_selectionne = request.GET.get('profil', '')
    if request.method == 'POST':
        profil_selectionne = request.POST.get('profil', '').strip()
        identifiant = request.POST.get('identifiant', '').strip()
        # username = request.POST.get('username')
        password = request.POST.get('password', '') 
        utilisateur = None
        # recherche par username
        try:
            utilisateur = User.objects.get(username = identifiant) 
        except User.DoesNotExist:
            try:
                utilisateur = User.objects.get(email__iexact = identifiant)
            except User.DoesNotExist:
                utilisateur = None
        # verif du mot de passe
        if utilisateur is not None:
            utilisateur_authentifie = authenticate(request, username= utilisateur.username, password=password)
            if utilisateur_authentifie is not None:         
                profil_utilisateur = utilisateur_authentifie.profil
                if (profil_selectionne and profil_selectionne != profil_utilisateur.type_profil):
                    contexte={
                        'erreur':'ce compte appartient pas a cet profil',
                        'profil': profil_selectionne
                    }
                    return render(request, 'conseil/connexion.html', contexte)
                login(request, utilisateur_authentifie)
                return redirect('conseil:dashboard')
        contexte ={
            'erreur':'utilsateur ou mot de passe incorrect.',
            'profil': profil_selectionne,
        }
        return render(request, 'conseil/connexion.html', contexte)  
    return render(request, 'conseil/connexion.html',{'profil':profil_selectionne},)
@login_required
def dashboard(request):
    profil = request.user.profil
    consultations_recentes = profil.consultation.order_by('-date_consultation')[:5]
    contexte = {
        'profil':profil,
        'consultations_recentes': consultations_recentes,
    }
    return render(request, 'conseil/dashboard.html', contexte)

    """ if not request.user.is_authenticated:
        return redirect('conseil:login')
    return render(request, 'conseil/dashboard.html') """

# preferences
@login_required
def preferences(request):
    profil = request.user.profil
    if request.method == 'POST':
        form = PreferencesForm(request.POST)
        if form.is_valid():
            produits=[
                produit.strip()
                for produit in form.cleaned_data['produits_preferes'].split(',')
                if produit.strip()
            ]
            conseils=[
                conseil.strip()
                for conseil in form.cleaned_data['types_conseils'].split(',')
                if conseil.strip()               
            ]
            profil.preferences = {
                'produits_preferes': produits,
                'types_conseils': conseils,
                'objectifs': form.cleaned_data['objectifs'],
            }
            profil.save()
            return redirect('conseil:dashboard')
    else:
        preferences_existantes = profil.preferences or {}
        form = PreferencesForm(
            initial={
                'produits_preferes':', '.join(preferences_existantes.get('produits_preferes',[])),
                'types_conseils':', '.join(preferences_existantes.get('types_conseils',[])),
                'objectifs': preferences_existantes.get('objectifs',''),
            })
    return render(request,'conseil/preferences.html',
                {'form':form,'profil':profil,}
                )  

# deconnexion
def deconnexion(request):
    logout(request)
    return redirect('conseil:accueil')  
 
 # regroupement
def regrouper_consultations_pardate(consultations):
    groupes = []
    aujourdhui = timezone.localdate()
    hier = aujourdhui - timedelta(days=1)
    for date, elements in groupby(consultations, key=lambda c:timezone.localtime(c.date_consultation).date()):
        if date == aujourdhui:
            libelle= 'Aujourd\'hui'
        elif date == hier:
            libelle = 'Hier'
        else:
            libelle = date_format(date, 'j F Y')
        groupes.append({'date': date, 'libelle':libelle, 'consultations':list(elements)})
    return groupes
         
# page conseil
def page_conseil(request, profil):
    profil_utilisateur = request.user.profil
    
    # verification du profil de l'utilisateur
    if profil != profil_utilisateur.type_profil:
        return redirect('conseil:dashboard')
    
    #recuperation de la conversation
    conversations = Conversation.objects.filter(
        consultations__profil=profil_utilisateur).distinct().order_by('-date_modification')
    nouvelle_conversation = request.GET.get('nouvelle') == '1'
    
    # recuperation de l'id transmi en get ou en post
    conversation_id = (request.POST.get('conversation_id') or request.GET.get('conversation'))
    
    conversation = None
    # Chargement de la conversation 
    if not nouvelle_conversation and conversation_id:
        conversation = get_object_or_404(Conversation.objects.filter(consultations__profil=profil_utilisateur).distinct(),
                                         id=conversation_id)
    elif not nouvelle_conversation:
        conversation = conversations.first()
    # charger les consultations de la conversation
    if conversation:
        consultations = conversation.consultations.filter(profil=profil_utilisateur).order_by('date_consultation')
    else:
        consultations = Consultation.objects.none()
    
    derniere_consultation = consultations.order_by('-date_consultation').first()
    produit_selectionne = (derniere_consultation.produit if derniere_consultation else '')
                         
   
    contexte = {
        'profil':profil_utilisateur,
        'conversation': conversation,
        'conversations': conversations,
        'consultations': consultations,
        'question':'',
        'produit_selectionne':produit_selectionne,
        'resultat':None,
        'erreur_api':None,
        'produits':produits_disponible
    }
    # traitement du formulaire
    if request.method =='POST':
        question = request.POST.get('question', '').strip()
        produit = request.POST.get('produit', produit_selectionne).strip()
        contexte['question'] = question
        contexte['produit_selectionne']= produit
        if not question or not produit:
            contexte['erreur_api'] = 'Veuillez saisir votre question et selectionner un produit'
        else:
            derniers_echanges = list(consultations.order_by('-date_consultation')[:5])
            derniers_echanges.reverse()
            historique = [
                {
                    'question': c.question,
                    'reponse': c.reponse
                }
                for c in derniers_echanges
            ]
            try:
                resultat = demander_conseil(question, produit, profil_utilisateur, historique=historique)
                contexte['resultat'] = resultat
                # creation de la conversation si elle n'existe pas
                if conversation is None:
                    conversation = Conversation.objects.create(titre=question[:200])
                # Enregistrement de la consultation dans la conversation
                Consultation.objects.create(
                    profil = profil_utilisateur,
                    question = question,
                    reponse = resultat.get('reponse', ''),
                    conseils = resultat.get('conseils', []),
                    sources = resultat.get('sources', []),
                    fiabilite = resultat.get('fiabilite', ''),
                    produit = produit,
                    conversation = conversation    
                )
                # mise à jour de la date de modification
                conversation.save()
                # rechargement
                contexte['conversation'] = conversation
                contexte['conversations'] = Conversation.objects.filter(
                    consultations__profil=profil_utilisateur).distinct().order_by('-date_modification')
                contexte['consultations'] = conversation.consultations.filter(
                    profil=profil_utilisateur).order_by('date_consultation')
            except requests.RequestException:
                contexte['erreur_api'] = 'Service indisponible'  
    contexte['groupes_consultations'] = (regrouper_consultations_pardate(contexte['consultations']))             
    return render(request, 'conseil/conseils.html', contexte)

# page de test du rag
def test_conseil(request):
    resultat = demander_conseil('comment transformer la mangue?')
    return JsonResponse(resultat)
    
