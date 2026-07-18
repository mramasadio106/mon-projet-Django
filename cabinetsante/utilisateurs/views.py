from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout

def login_view(request):
    # Si l'utilisateur est déjà connecté, on le redirige directement vers le tableau de bord
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    error = None
    
    # Si le formulaire est soumis (Méthode POST)
    if request.method == 'POST':
        nom_util = request.POST.get('username')
        mot_passe = request.POST.get('password')
        
        # Authentification native Django (vérifie le username et le mot de passe hashé)
        user = authenticate(request, username=nom_util, password=mot_passe)
        
        if user is not None:
            login(request, user)  # Ouvre la session utilisateur
            return redirect('dashboard')  # Redirige vers l'agenda du jour
        else:
            error = "Identifiants invalides. Veuillez réessayer."  # Message d'erreur
            
    return render(request, 'login.html', {'error': error})

def logout_view(request):
    logout(request)  # Ferme la session
    return redirect('login')  # Renvoie vers la page de connexion