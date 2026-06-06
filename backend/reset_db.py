from app.database import engine, Base, SessionLocal
from app.models import *
from app.seed_doctors import seed
from app.models import CabinetMedical

def reset():
    print("Dropping all tables...")
    Base.metadata.drop_all(bind=engine)
    print("Creating all tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        print("Création du premier cabinet médical...")
        cabinet = CabinetMedical(
            nom="Cabinet Central d'Ophtalmologie",
            adresse="123 Rue de la Santé, Centre Ville",
            telephone="0522123456"
        )
        db.add(cabinet)
        db.commit()
    finally:
        db.close()

    print("Seeding database...")
    seed()

if __name__ == "__main__":
    reset()
