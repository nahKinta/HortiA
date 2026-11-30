from django.db import models
from django.contrib.auth.models import User

class Profil(models.Model):
    types_profil =[
        ('consommateur', 'Consommateur'),
        ('restaurant', 'Restaurant'),
        ('hotel', 'Hôtel'),
        ('grossiste', 'Grossiste')
    ]
    
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    type_profil = models.CharField(max_length=20, choices=types_profil)
    telephone = models.CharField(max_length= 20, blank=True)
    nom_structure = models.CharField(max_length=100, blank=True)
    preferences = models.JSONField(default=dict, blank= True)
    date_creation = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f'{self.utilisateur.username} - {self.get_type_profil_display()}'

class Consultation(models.Model):
    profil = models.ForeignKey(Profil, on_delete= models.SET_NULL, null= True, blank=True, related_name='consultation')
    question = models.TextField()
    reponse = models.TextField()
    conseils = models.JSONField(default=list, blank=True)
    sources= models.JSONField(default=list, blank=True)
    fiabilite = models.CharField(max_length=100, blank=True)
    date_consultation = models.DateTimeField(auto_now_add=True)
    produit = models.CharField(max_length=50, blank=True)
    conversation = models.ForeignKey('Conversation', on_delete=models.CASCADE, null=True, blank=True, related_name='consultations')
    def __str__(self):
        return f'{self.profil.utilisateur.username} - {self.question[:50]}'
    
class Conversation(models.Model):
    titre = models.CharField(max_length=200, default='Nouvelle conversation')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)
    def __str__(self):
        return self.titre