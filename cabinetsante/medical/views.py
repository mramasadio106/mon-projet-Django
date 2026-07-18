from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse
from django.db.models import Q
from utilisateurs.models import Utilisateur
from .models import RendezVous, Patient, Consultation

import random
import io

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


@login_required(login_url='login')
def dashboard(request):
    """Vue pour l'agenda du jour et les statistiques (Tableau de bord)"""
    aujourd_hui = timezone.now().date()
    
    # Si c'est un patient, on filtre uniquement ses propres RDV
    if request.user.role == 'PATIENT':
        rdv_du_jour = RendezVous.objects.filter(patient__utilisateur=request.user).order_by('date_heure')
    else:
        rdv_du_jour = RendezVous.objects.filter(date_heure__date=aujourd_hui).order_by('date_heure')
    
    context = {
        'rdv_du_jour': rdv_du_jour,
        'total_rdv': rdv_du_jour.count(),
        'confirmes': rdv_du_jour.filter(statut='CONFIRME').count(),
        'en_attente': rdv_du_jour.filter(statut='ATTENTE').count(),
        'annules': rdv_du_jour.filter(statut='ANNULE').count(),
        'date_aujourd_hui': aujourd_hui,
    }
    return render(request, 'tableau_de_bord.html', context)


@login_required(login_url='login')
def liste_patients(request):
    """Vue pour afficher le registre des patients avec barre de recherche multicritère"""
    if request.user.role == 'PATIENT':
        return redirect('dashboard')
        
    query = request.GET.get('q', '')
    patients = Patient.objects.all().order_by('utilisateur__last_name')
    
    # Point 9 : Recherche par nom, numéro de dossier ou date de naissance
    if query:
        patients = patients.filter(
            Q(utilisateur__last_name__icontains=query) |
            Q(utilisateur__first_name__icontains=query) |
            Q(numero_dossier__icontains=query) |
            Q(date_naissance__icontains=query)
        )
        
    return render(request, 'patients.html', {'patients': patients, 'query': query})


@login_required(login_url='login')
def ajouter_patient(request):
    """Vue pour ajouter un nouveau patient (Compte + Fiche Dossier)"""
    if request.user.role == 'PATIENT':
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        telephone = request.POST.get('telephone')
        date_naissance = request.POST.get('date_naissance')
        allergies = request.POST.get('allergies')
        antecedents = request.POST.get('antecedents')

        if Utilisateur.objects.filter(username=username).exists():
            messages.error(request, f"Le nom d'utilisateur '{username}' est déjà utilisé.")
            return render(request, 'ajouter_patient.html')

        nouvel_user = Utilisateur.objects.create_user(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            telephone=telephone,
            role='PATIENT'
        )

        annee = timezone.now().year
        num_aleatoire = random.randint(1000, 9999)
        numero_dossier = f"CS-{annee}-{num_aleatoire}"

        Patient.objects.create(
            utilisateur=nouvel_user,
            date_naissance=date_naissance,
            numero_dossier=numero_dossier,
            allergies=allergies,
            antecedents=antecedents
        )

        messages.success(request, f"Le dossier médical {numero_dossier} a été ouvert avec succès.")
        return redirect('liste_patients')

    return render(request, 'ajouter_patient.html')


@login_required(login_url='login')
def ajouter_rendezvous(request):
    """Vue pour planifier un nouveau rendez-vous (Médecin / Secrétaire)"""
    if request.user.role == 'PATIENT':
        return redirect('dashboard')
        
    if request.method == 'POST':
        patient_id = request.POST.get('patient_id')
        date_heure = request.POST.get('date_heure')
        statut = request.POST.get('statut')
        
        patient = get_object_or_404(Patient, id=patient_id)
        
        RendezVous.objects.create(
            patient=patient,
            date_heure=date_heure,
            statut=statut
        )
        
        messages.success(request, f"Rendez-vous planifié pour {patient.utilisateur.get_full_name()}.")
        return redirect('dashboard')
        
    patients = Patient.objects.all().order_by('utilisateur__last_name')
    return render(request, 'ajouter_rendezvous.html', {'patients': patients})


@login_required(login_url='login')
def nouvelle_consultation(request, patient_id):
    """Permet au médecin de saisir une consultation et de consulter l'historique"""
    if request.user.role != 'MEDECIN':
        return redirect('dashboard')
        
    patient = get_object_or_404(Patient, id=patient_id)
    historique = Consultation.objects.filter(patient=patient).order_by('-date_consultation')
    
    if request.method == 'POST':
        motif = request.POST.get('motif')
        diagnostic = request.POST.get('diagnostic')
        prescription = request.POST.get('prescription')
        
        consultation = Consultation.objects.create(
            patient=patient,
            medecin=request.user,
            motif=motif,
            diagnostic=diagnostic,
            prescription=prescription
        )
        
        messages.success(request, "Consultation enregistrée. L'ordonnance est prête.")
        return redirect('generer_ordonnance_pdf', consultation_id=consultation.id)
        
    return render(request, 'nouvelle_consultation.html', {'patient': patient, 'historique': historique})


@login_required(login_url='login')
def generer_ordonnance_pdf(request, consultation_id):
    """Génère automatiquement l'ordonnance au format PDF avec la charte graphique"""
    consultation = get_object_or_404(Consultation, id=consultation_id)
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    story = []
    
    styles = getSampleStyleSheet()
    style_titre = ParagraphStyle('Titre', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor("#0A3D62"), spaceAfter=20)
    style_normal = ParagraphStyle('Normal', parent=styles['Normal'], fontSize=11, leading=16)
    style_ordonnance = ParagraphStyle('Ordonnance', parent=styles['Normal'], fontSize=12, leading=20, textColor=colors.HexColor("#1E293B"))
    
    # En-tête (Charte #0A3D62)
    story.append(Paragraph("<b>CabinetSanté</b>", style_titre))
    story.append(Paragraph(f"Dr. {consultation.medecin.get_full_name()} — Médecin Généraliste", style_normal))
    story.append(Paragraph("Cabinet Médical de Proximité", style_normal))
    story.append(Spacer(1, 20))
    
    # Ligne de séparation cyan (#00B4D8)
    d = Table([[""]], colWidths=[520], rowHeights=[2])
    d.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#00B4D8"))]))
    story.append(d)
    story.append(Spacer(1, 20))
    
    # Données du patient et Date
    date_str = consultation.date_consultation.strftime("%d/%m/%Y")
    story.append(Paragraph(f"<b>Date :</b> {date_str}", style_normal))
    story.append(Paragraph(f"<b>Patient :</b> {consultation.patient.utilisateur.get_full_name()}", style_normal))
    story.append(Paragraph(f"<b>N° Dossier :</b> {consultation.patient.numero_dossier}", style_normal))
    story.append(Spacer(1, 30))
    
    # Titre de la section
    style_centre = ParagraphStyle('Centre', parent=styles['Heading2'], fontSize=18, alignment=1, textColor=colors.HexColor("#0A3D62"), spaceAfter=20)
    story.append(Paragraph("ORDONNANCE", style_centre))
    story.append(Spacer(1, 10))
    
    # Prescription médicale
    prescription_html = consultation.prescription.replace('\n', '<br/>')
    story.append(Paragraph(prescription_html, style_ordonnance))
    
    doc.build(story)
    buffer.seek(0)
    
    return FileResponse(buffer, as_attachment=False, filename=f"Ordonnance_{consultation.patient.utilisateur.last_name}_{date_str}.pdf")