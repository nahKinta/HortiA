from django.shortcuts import render,redirect
from django.http import JsonResponse
from .services import demander_conseil
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from . form import InscriptionForm, PreferencesForm
from conseil.models import Profil
from conseil.models import Consultation
import requests
from django.contrib.auth.models import User

profiles_valides ={
    'consommateur':'Consommateur',
    'restaurant':'Restaurant',
    'hotel':'Hôtel',
    'grossiste':'Grossiste'
}
suggestion_profil ={
    'consommateur':[
        'Que peut-on faire avec les produits locaux de saison ?',
        'Comment conserver les fruits et légumes plus longtemps ?',
        'Quelles recettes équilibrées peut-on préparer avec des produits locaux ?',
        'Comment améliorer l\'alimentation des enfants avec les produits locaux ?',],
    'restaurant':[
        'Quels produits locaux sont intéressants pour un menu de restaurant ?',
        'Proposez-moi un menu équilibré à base de produits locaux.',
        'Quelles recettes peut-on préparer avec les légumes de saison ?',
        'Comment valoriser les fruits locaux dans un restaurant ?',],
    'hotel':[
        'Quels fruits locaux peut-on proposer au petit-déjeuner ?',
        'Proposez-moi un menu équilibré à base de produits locaux.',
        'Comment valoriser les produits locaux dans un buffet ?',
        'Quelles méthodes de conservation sont adaptées aux hôtels ?',],
    'grossiste':[
        'Quels produits horticoles sont intéressants à valoriser en saison ?',
        'Comment conserver les fruits et légumes après récolte ?',
        'Quelles transformations permettent de prolonger la durée de conservation ?',
        'Comment valoriser les produits horticoles locaux ?',],
}

produits_disponible=[
    'mangue',
    'bissap',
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
        profil_selectionne = request.POST.get('profil', '')
        identifiant = request.POST.get('identifiant', '').strip()
        # username = request.POST.get('username')
        password = request.POST.get('password') 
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
                profil_utilisateur = utilisateur.profil
                if profil_selectionne != profil_utilisateur.type_profil:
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
    suggestions = suggestion_profil.get(profil.type_profil, [])
    consultations_recentes = profil.consultation.order_by('-date_consultation')[:5]
    contexte = {
        'profil':profil,
        'suggestions':suggestions,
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
         
# page conseil
def page_conseil(request, profil):
    profil_utilisateur = request.user.profil
    question = request.GET.get('question','').strip()
    produit_selectionne = request.GET.get('produit', '').strip()
    if profil != profil_utilisateur.type_profil:
        return redirect('conseil:dashboard')
    contexte = {
        'profil':profil_utilisateur,
        'question':question,
        'produit_selectionne':produit_selectionne,
        'resultat':None,
        'erreur_api':None,
        'produits':produits_disponible
    }
    if request.method =='POST':
        question = request.POST.get('question', '').strip()
        produit = request.POST.get('produit', '').strip()
        contexte['question'] = question
        contexte['produit_selectionne']= produit
        if question and produit:
            try:
                resultat = demander_conseil(question, produit, profil_utilisateur)
                contexte['resultat'] = resultat
                Consultation.objects.create(
                    profil = profil_utilisateur,
                    question = question,
                    reponse = resultat.get('reponse', ''),
                    conseils = resultat.get('conseils', []),
                    sources = resultat.get('sources', []),
                    fiabilite = resultat.get('fiabilite', ''),
                )
            except requests.RequestException:
                contexte['erreur_api'] = 'Service indisponible'               
    return render(request, 'conseil/conseils.html', contexte)

# page de test du rag
def test_conseil(request):
    resultat = demander_conseil('comment transformer la mangue?')
    return JsonResponse(resultat)
    
