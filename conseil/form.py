from django import forms
from django.db import transaction
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profil
class InscriptionForm(UserCreationForm):
    prenom = forms.CharField(max_length=50, required=True, label='Prenom')
    nom = forms.CharField(max_length=50, required=True, label='Nom')
    email = forms.EmailField(required=False, label='Adresse Email')
    telephone = forms.CharField(max_length=20, required=False, label='Telephone')
    nom_structure = forms.CharField(max_length=100, required=False, label='Nom de la Structure')
    class Meta:
        model = User
        fields = ['username', 'prenom','nom','email','telephone', 'nom_structure','password1','password2',]
        labels={
            'username':'Nom d\'utilisateur',
            'password1':'Mot de passe',
            'password2':'Confirmation du mot de passe',
        }
    def __init__(self, *args, profil=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.profil = profil
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
    @transaction.atomic    
    def save(self, commit = True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['prenom']
        user.last_name = self.cleaned_data['nom']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            Profil.objects.create(utilisateur = user,
                                type_profil = self.profil,
                                telephone = self.cleaned_data['telephone'],
                                nom_structure = self.cleaned_data['nom_structure'],)
        return user

class PreferencesForm(forms.Form):
    produits_preferes = forms.CharField(
        label='Produits que vous utilisez ou appréciez',
        required=False,
        widget= forms.TextInput(attrs={'class':'form-control',
                                       'placeholder':'exemple: mangue, tomate'})
    )
    types_conseils = forms.CharField(
            label='Types de conseils qui vous intéressent',
            required=False,
            widget= forms.TextInput(attrs={'class':'form-control',
                                           'placeholder':'exemple: recettes, conservation, nutrition'})
        )
    objectifs = forms.CharField(
            label='Vos objectifs',
            required=False,
            widget= forms.Textarea(attrs={'class':'form-control',
                                          'row':3,
                                           'placeholder':'decrivez vos besoins.......'})
        )
    
    