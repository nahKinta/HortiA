import requests

url_api_rag = 'http://127.0.0.1:8001/conseil/'

def demander_conseil(question):
    donnees = {'question': question}
    
    try:
        reponse = requests.post(url_api_rag, json= donnees, timeout= 180)
        reponse.raise_for_status
        return reponse.json()
    except requests.RequestException:
        return{
            'reponse':'service indisponible',
            'conseils':[],
            'sources':[],
            'fiabilite':[]
        }
    