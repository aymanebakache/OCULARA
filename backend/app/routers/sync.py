# app/routers/sync.py
"""
Router de synchronisation multi-cabinets.
Gère les webhooks entrants depuis les apps internes des cabinets
et la distribution des RDV vers ces apps.
"""
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, Header, HTTPException, Query, BackgroundTasks, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import RendezVous, Creneau, CabinetIntegration, CabinetMedical, User
from app.services.sync_service import verify_webhook_secret, push_to_internal_app

router = APIRouter(prefix="/sync", tags=["Synchronisation Multi-Cabinets"])


# ─── Schémas Pydantic ────────────────────────────────────────────────────────

class WebhookAppointmentCreated(BaseModel):
    cabinet_id: str
    creneau_id: str
    ophtalmologue_id: str
    nom_patient: str
    prenom_patient: str
    telephone: str
    email_contact: Optional[str] = None
    motif: Optional[str] = None
    source: Optional[str] = "interne"


class WebhookAppointmentCancelled(BaseModel):
    cabinet_id: str
    rdv_id: str


class PushAppointmentPayload(BaseModel):
    rdv_id: str


# ─── Endpoints ───────────────────────────────────────────────────────────────

@router.post(
    "/webhook/appointment-created",
    status_code=201,
    summary="Webhook : RDV créé depuis une app interne",
    description="Reçoit un RDV depuis une application interne de cabinet et l'enregistre dans l'agenda central.",
)
def webhook_appointment_created(
    payload: WebhookAppointmentCreated,
    x_webhook_secret: Optional[str] = Header(None, alias="X-Webhook-Secret"),
    db: Session = Depends(get_db),
):
    # Vérifier le secret webhook
    if not verify_webhook_secret(x_webhook_secret or "", payload.cabinet_id, db):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Secret webhook invalide ou manquant",
        )

    # Vérifier que le créneau existe et est disponible
    creneau = db.query(Creneau).filter(
        Creneau.id == payload.creneau_id,
        Creneau.disponible == True,
    ).first()

    if not creneau:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Créneau introuvable ou déjà réservé",
        )

    import secrets
    rdv = RendezVous(
        id=str(uuid.uuid4()),
        creneau_id=payload.creneau_id,
        ophtalmologue_id=payload.ophtalmologue_id,
        nom_patient=payload.nom_patient,
        prenom_patient=payload.prenom_patient,
        telephone=payload.telephone,
        email_contact=payload.email_contact,
        motif=payload.motif,
        source=payload.source or "interne",
        statut="EN_ATTENTE",
        cancel_token=secrets.token_urlsafe(16),
        token_modification=secrets.token_urlsafe(16),
    )
    db.add(rdv)

    creneau.disponible = False
    creneau.statut_affichage = "COMPLET"
    db.commit()
    db.refresh(rdv)

    # Mettre à jour la date de dernière sync
    integration = db.query(CabinetIntegration).filter(
        CabinetIntegration.cabinet_id == payload.cabinet_id
    ).first()
    if integration:
        integration.derniere_sync = datetime.utcnow()
        db.commit()

    return {"message": "RDV enregistré dans l'agenda central", "rdv_id": rdv.id}


@router.post(
    "/webhook/appointment-cancelled",
    summary="Webhook : annulation depuis une app interne",
    description="Reçoit une annulation depuis une app interne et libère le créneau dans l'agenda central.",
)
def webhook_appointment_cancelled(
    payload: WebhookAppointmentCancelled,
    x_webhook_secret: Optional[str] = Header(None, alias="X-Webhook-Secret"),
    db: Session = Depends(get_db),
):
    if not verify_webhook_secret(x_webhook_secret or "", payload.cabinet_id, db):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Secret webhook invalide ou manquant",
        )

    rdv = db.query(RendezVous).filter(RendezVous.id == payload.rdv_id).first()
    if not rdv:
        raise HTTPException(status_code=404, detail="RDV introuvable")

    if rdv.statut == "ANNULE":
        return {"message": "RDV déjà annulé"}

    rdv.statut = "ANNULE"

    if rdv.creneau_id:
        creneau = db.query(Creneau).filter(Creneau.id == rdv.creneau_id).first()
        if creneau:
            creneau.disponible = True
            creneau.statut_affichage = "DISPONIBLE"

    db.commit()
    return {"message": "RDV annulé et créneau libéré", "rdv_id": rdv.id}


@router.get(
    "/cabinets/{cabinet_id}/slots",
    summary="Créneaux disponibles d'un cabinet (pour le portail)",
    description="Retourne les créneaux disponibles d'un cabinet pour une date donnée.",
)
def get_cabinet_slots(
    cabinet_id: str,
    date: str = Query(..., description="Date souhaitée (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    from datetime import date as date_type
    try:
        target_date = date_type.fromisoformat(date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Format de date invalide. Utilisez YYYY-MM-DD.")

    # Récupérer les médecins du cabinet
    medecins = db.query(User).filter(
        User.cabinet_id == cabinet_id,
        User.role == "ophtalmologue",
        User.is_active == True,
    ).all()

    slots_par_medecin = []
    for medecin in medecins:
        creneaux = db.query(Creneau).filter(
            Creneau.ophtalmologue_id == medecin.id,
            Creneau.date == target_date,
            Creneau.disponible == True,
        ).all()

        if creneaux:
            slots_par_medecin.append({
                "medecin_id": medecin.id,
                "medecin_nom": f"Dr {medecin.prenom} {medecin.nom}",
                "specialite": medecin.specialite,
                "creneaux": [
                    {
                        "creneau_id": c.id,
                        "heure_debut": str(c.heure_debut)[:5],
                        "heure_fin": str(c.heure_fin)[:5],
                    }
                    for c in creneaux
                ],
            })

    return {"cabinet_id": cabinet_id, "date": date, "medecins": slots_par_medecin}


@router.post(
    "/cabinets/{cabinet_id}/push-appointment",
    summary="Pousser un RDV vers l'app interne du cabinet",
    description="Envoie un RDV créé dans le portail vers l'application interne du cabinet (tâche de fond).",
)
async def push_appointment_to_cabinet(
    cabinet_id: str,
    payload: PushAppointmentPayload,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    rdv = db.query(RendezVous).filter(RendezVous.id == payload.rdv_id).first()
    if not rdv:
        raise HTTPException(status_code=404, detail="RDV introuvable")

    creneau = db.query(Creneau).filter(Creneau.id == rdv.creneau_id).first()

    rdv_data = {
        "rdv_id": rdv.id,
        "cabinet_id": cabinet_id,
        "nom_patient": rdv.nom_patient,
        "prenom_patient": rdv.prenom_patient,
        "telephone": rdv.telephone,
        "email_contact": rdv.email_contact,
        "motif": rdv.motif,
        "statut": rdv.statut,
        "date": str(creneau.date) if creneau else None,
        "heure_debut": str(creneau.heure_debut)[:5] if creneau else None,
        "source": rdv.source,
    }

    background_tasks.add_task(push_to_internal_app, cabinet_id, rdv_data, db)
    return {"message": "Synchronisation en cours (tâche de fond)", "rdv_id": rdv.id}
