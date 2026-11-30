from django.contrib import admin
from .models import Profil, Consultation, Conversation

# Register your models here.
@admin.register(Profil)
class ProfilAdmin(admin.ModelAdmin):
    list_display=(
        'utilisateur',
        'type_profil',
        'nom_structure',
        'date_creation',
    )
    list_filter = ('type_profil',)
    search_fields = (
        'utilisateur__username',
        'nom_structure',
    )
@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display=(
        'profil',
        'question',
        'fiabilite',
        'date_consultation',
    )
    list_filter = ('profil__type_profil',)
    search_fields = ('question', 'reponse', 'profil__utilisateur__username',)
    readonly_fields =('date_consultation',)
    
@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = (
        'titre',
        'date_creation',
        'date_modification',
        'active',
    )
    list_filter = ('active',)
    search_fields = ('titre',)
    readonly_fields = ('date_creation', 'date_modification',)   
    
    