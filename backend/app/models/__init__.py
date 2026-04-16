"""All SQLAlchemy models."""

from app.models.etablissement import Etablissement
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.liaison import LiaisonMedecinPatient
from app.models.rendezvous import RendezVous
from app.models.alerte import Alerte
from app.models.message import Message
from app.models.rappel_medicament import RappelMedicament
from app.models.questionnaire import Questionnaire
from app.models.modele_suivi import ModeleSuivi
from app.models.notation import Notation
from app.models.campagne import Campagne

__all__ = [
    "Etablissement", "Medecin", "Patient", "LiaisonMedecinPatient",
    "RendezVous", "Alerte", "Message", "RappelMedicament",
    "Questionnaire", "ModeleSuivi", "Notation", "Campagne",
]
