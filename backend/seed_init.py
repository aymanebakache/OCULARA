from app.database import SessionLocal
from app.models import CabinetMedical
from app.seed_doctors import seed

def init_db():
    db = SessionLocal()
    try:
        cabinets = db.query(CabinetMedical).all()
        if not cabinets:
            print("Création du premier cabinet médical...")
            cabinet = CabinetMedical(
                nom="Cabinet Central d'Ophtalmologie",
                adresse="123 Rue de la Santé, Centre Ville",
                telephone="0522123456"
            )
            db.add(cabinet)
            db.commit()
            print("Cabinet créé avec succès.")
    finally:
        db.close()

    print("Lancement du seed de docteurs...")
    seed()

if __name__ == "__main__":
    init_db()
