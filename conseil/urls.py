from django.urls import path
from . import views


app_name='conseil'
urlpatterns = [
    path('', views.accueil, name= 'accueil'),
    path('inscription/', views.inscription, name= 'inscription'),
    path('connexion/', views.connexion , name= 'login'),
    path('deconnexion/',views.deconnexion, name= 'logout'),
    path('dashboard/', views.dashboard, name= 'dashboard'),
    path('preferences/', views.preferences, name= 'preferences'),
    path('conseil/<str:profil>/', views.page_conseil, name= 'page_conseil'),
    path('conseil/public/stream/', views.conseil_public_stream, name= 'conseil_public_stream'),
    path('malimonde/', views.mali_monde, name= 'malimonde'),
    path('inspiration/', views.inspiration, name= 'inspiration'),
    
    
    path('test-conseil/', views.test_conseil, name='test_conseil'),
]
