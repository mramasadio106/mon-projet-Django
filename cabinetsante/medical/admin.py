from django.contrib import admin
from .models import Patient, RendezVous

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('numero_dossier', 'get_patient_name', 'date_naissance')
    search_fields = ('numero_dossier', 'utilisateur__last_name', 'utilisateur__first_name')

    def get_patient_name(self, obj):
        return f"{obj.utilisateur.last_name} {obj.utilisateur.first_name}"
    get_patient_name.short_description = 'Patient'

@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ('patient', 'date_heure', 'statut')
    list_filter = ('statut', 'date_heure')