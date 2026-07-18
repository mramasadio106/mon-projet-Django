from django.urls import path
from django.contrib.auth import views as auth_views # <-- Étape 1 : On importe les vues d'authentification de Django
from django.views.generic import RedirectView
from medical.views import dashboard, liste_patients, ajouter_patient, ajouter_rendezvous
from medical.views import nouvelle_consultation, generer_ordonnance_pdf

urlpatterns = [
    # Redirection de la racine
    path('', RedirectView.as_view(url='dashboard/', permanent=False), name='racine'), 
    
    # Étape 2 : On ajoute les routes de connexion / déconnexion requises par base.html
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    
    # Vos routes médicales existantes
    path('dashboard/', dashboard, name='dashboard'),
    path('dashboard/nouveau-rdv/', ajouter_rendezvous, name='ajouter_rendezvous'),
    path('patients/', liste_patients, name='liste_patients'),
    path('patients/nouveau/', ajouter_patient, name='ajouter_patient'),
    path('patients/<int:patient_id>/consulter/', nouvelle_consultation, name='nouvelle_consultation'),
    path('consultation/<int:consultation_id>/pdf/', generer_ordonnance_pdf, name='generer_ordonnance_pdf'),
]