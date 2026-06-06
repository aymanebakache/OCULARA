# app/routers/conflicts.py
"""
Détection de conflits de rendez-vous inter-cabinets.
Un patient (identifié par son téléphone) ne peut pas avoir
deux RDV au même créneau horaire, même dans des cabinets différents.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date as date_type, time as time_type, datetime

from app.database import get_db
from app.models import RendezVous, Creneau, User, CabinetMedical

router = APIRouter(prefix="/conflicts", tags=["Détection de conflits"])


@router.get(
    "/check",
    summary="Vérifier un conflit de RDV inter-cabinets",
    description=(
        "Cherche si le patient (identifié par son téléphone) a déjà un RDV "
        "dans n'importe quel cabinet au même créneau horaire."
    ),
)
def check_conflict(
    telephone: str = Query(..., description="Numéro de téléphone du patient"),
    date: date_type = Query(..., description="Date du créneau (YYYY-MM-DD)"),
    heure: str = Query(..., description="Heure de début du créneau (HH:MM)"),
    db: Session = Depends(get_db),
):
    """
    Retourne : { conflit: bool, cabinet_nom: str|null, heure: str|null, rdv_id: str|null }
    """
    # Normaliser le téléphone (supprimer espaces et tirets)
    telephone_clean = telephone.replace(" ", "").replace("-", "").strip()

    # Convertir l'heure en objet time pour comparaison
    try:
        heure_obj = time_type.fromisoformat(heure[:5])  # "HH:MM"
    except ValueError:
        return {"conflit": False, "cabinet_nom": None, "heure": None, "rdv_id": None}

    # Rechercher les RDV actifs (non annulés) pour ce patient à cette date et heure
    resultats = (
        db.query(RendezVous, Creneau, User, CabinetMedical)
        .join(Creneau, RendezVous.creneau_id == Creneau.id)
        .join(User, RendezVous.ophtalmologue_id == User.id)
        .join(CabinetMedical, User.cabinet_id == CabinetMedical.id)
        .filter(
            RendezVous.telephone.ilike(f"%{telephone_clean[-9:]}%"),  # Comparer les 9 derniers chiffres
            RendezVous.statut != "ANNULE",
            Creneau.date == date,
        )
        .all()
    )

    for rdv, creneau, medecin, cabinet in resultats:
        rdv_heure = creneau.heure_debut
        # Vérifier chevauchement : même heure de début OU le nouveau créneau est dans un créneau existant
        if rdv_heure is not None:
            rdv_heure_str = str(rdv_heure)[:5]
            if rdv_heure_str == heure[:5]:
                return {
                    "conflit": True,
                    "cabinet_nom": cabinet.nom,
                    "heure": rdv_heure_str,
                    "rdv_id": rdv.id,
                    "medecin": f"Dr {medecin.prenom} {medecin.nom}",
                }

    return {"conflit": False, "cabinet_nom": None, "heure": None, "rdv_id": None}
