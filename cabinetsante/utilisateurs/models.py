from django.contrib.auth.models import AbstractUser
from django.db import models

class Utilisateur(AbstractUser):
    ROLE_CHOICES = (
        ('MEDECIN', 'Médecin'),
        ('SECRETAIRE', 'Secrétaire'),
        ('PATIENT', 'Patient'),
    )
    role = models.CharField(max_length=15, choices=ROLE_CHOICES, default='PATIENT')
    telephone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"