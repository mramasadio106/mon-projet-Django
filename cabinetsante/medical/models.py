from django.db import models
from django.utils import timezone
from utilisateurs.models import Utilisateur
#from .models import Patient

class Patient(models.Model):
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, limit_choices_to={'role': 'PATIENT'})
    date_naissance = models.DateField()
    numero_dossier = models.CharField(max_length=20, unique=True)
    antecedents = models.TextField(blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)
    traitements_actuels = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.utilisateur.last_name} {self.utilisateur.first_name} - {self.numero_dossier}"

# VERIFIEZ BIEN CETTE CLASSE ET SON ORTHOGRAPHE :
class RendezVous(models.Model):
    STATUT_CHOICES = (
        ('ATTENTE', 'En attente'),
        ('CONFIRME', 'Confirmé'),
        ('ANNULE', 'Annulé'),
        ('REPROGRAMME', 'Reprogrammé'),
    )
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='rendezvous')
    date_heure = models.DateTimeField()
    statut = models.CharField(max_length=15, choices=STATUT_CHOICES, default='ATTENTE')

    def __str__(self):
        return f"RDV {self.patient} le {self.date_heure}"
    
class Consultation(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='consultations')
    medecin = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'MEDECIN'})
    date_consultation = models.DateTimeField(default=timezone.now)
    motif = models.TextField()
    diagnostic = models.TextField()
    prescription = models.TextField(help_text="Médicaments et posologie")
    
    def __str__(self):
        return f"Consultation de {self.patient.utilisateur.get_full_name()} le {self.date_consultation.strftime('%d/%m/%Y')}"