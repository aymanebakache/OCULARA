"""
services/sync_service.py
Service de synchronisation : pousse les RDV vers les apps internes des cabinets.
"""
import hmac
import hashlib
import httpx
from datetime import datetime
from sqlalchemy.orm import Session

from app.models import CabinetIntegration


async def push_to_internal_app(cabinet_id: str, rdv_data: dict, db: Session) -> None:
    """
    Envoie un RDV vers l'application interne d'un cabinet via HTTP POST.
    Appelé en tâche de fond (BackgroundTasks) — non bloquant.
    """
    integration = db.query(CabinetIntegration).filter(
        CabinetIntegration.cabinet_id == cabinet_id,
        CabinetIntegration.actif == True,
    ).first()

    if not integration or not integration.api_url:
        print(f"[SYNC] Aucune intégration active pour le cabinet {cabinet_id} — push ignoré.")
        return

    target_url = f"{integration.api_url.rstrip('/')}/appointments/incoming"
    headers = {"Content-Type": "application/json"}

    if integration.webhook_secret:
        headers["X-Webhook-Secret"] = integration.webhook_secret

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(target_url, json=rdv_data, headers=headers)
            response.raise_for_status()

        # Mettre à jour la date de dernière synchronisation
        integration.derniere_sync = datetime.utcnow()
        db.commit()
        print(f"[SYNC] RDV poussé vers {target_url} — statut {response.status_code}")

    except httpx.RequestError as exc:
        print(f"[SYNC] Erreur réseau lors du push vers {target_url}: {exc}")
    except httpx.HTTPStatusError as exc:
        print(f"[SYNC] Erreur HTTP {exc.response.status_code} depuis {target_url}: {exc.response.text}")


def verify_webhook_secret(received_secret: str, cabinet_id: str, db: Session) -> bool:
    """
    Vérifie le secret webhook reçu en en-tête X-Webhook-Secret.
    Utilise hmac.compare_digest pour éviter les timing attacks.
    """
    integration = db.query(CabinetIntegration).filter(
        CabinetIntegration.cabinet_id == cabinet_id,
        CabinetIntegration.actif == True,
    ).first()

    if not integration or not integration.webhook_secret:
        return False

    return hmac.compare_digest(received_secret, integration.webhook_secret)
