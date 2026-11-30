import requests

url_api_rag = 'http://127.0.0.1:8001/conseil/'

def demander_conseil(question, produit, profil=None, historique=None):
    if profil is not None:
        donnees_profil={
            'type':profil.type_profil,
            'nom_structure': profil.nom_structure,
        }
        preferences = profil.preferences or {}
    else:
        donnees_profil={
            'type': 'public',
            'nom_structure': None,
        }
        preferences={
            'produits_preferes':[],
            'types_conseils':[],
            'objectifs':'',
        }
        
    donnees = {
        'question': question,
        'produit':produit,
        'profil':donnees_profil,
        'preferences':{
            'produits_preferes': preferences.get('produits_preferes',[]),
            'types_conseils': preferences.get('types_conseils',[]),
            'objectifs': preferences.get('objectifs',''),
        },
        'historique': historique or []
        }   
    
    reponse = requests.post(url_api_rag, json= donnees, timeout= 300)
    reponse.raise_for_status()
    return reponse.json()
   
    