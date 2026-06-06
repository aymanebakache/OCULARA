"""
Script pour ajouter 2 nouveaux cabinets avec leurs médecins et leur équipe.
Usage (depuis le dossier backend/) :
    python seed_cabinets.py
"""

from app.auth import hash_password
from app.database import SessionLocal
from app.models import CabinetMedical, User

CABINETS = [
    {
        "nom": "Cabinet Oculaire Nord",
        "adresse": "45 Avenue Hassan II, Quartier Nord",
        "telephone": "0537456789",
        "medecins": [
            {
                "nom": "Rachidi",
                "prenom": "Omar",
                "email": "o.rachidi@ophta.ma",
                "specialite": "Glaucome et cataracte",
                "role": "ophtalmologue",
            },
            {
                "nom": "El Fassi",
                "prenom": "Nadia",
                "email": "n.elfassi@ophta.ma",
                "specialite": "Chirurgie réfractive",
                "role": "ophtalmologue",
            },
        ],
        "staff": [
            {
                "nom": "Tahiri",
                "prenom": "Amina",
                "email": "a.tahiri.nord@ophta.ma",
                "role": "orthoptiste",
            },
            {
                "nom": "Benmoussa",
                "prenom": "Saad",
                "email": "s.benmoussa.nord@ophta.ma",
                "role": "secretaire",
            },
        ],
    },
    {
        "nom": "Cabinet Vision Sud",
        "adresse": "12 Rue Ibn Rochd, Quartier Sud",
        "telephone": "0524789123",
        "medecins": [
            {
                "nom": "Idrissi",
                "prenom": "Houda",
                "email": "h.idrissi@ophta.ma",
                "specialite": "Rétine et uvéite",
                "role": "ophtalmologue",
            },
        ],
        "staff": [
            {
                "nom": "Zerrouk",
                "prenom": "Khadija",
                "email": "k.zerrouk.sud@ophta.ma",
                "role": "orthoptiste",
            },
            {
                "nom": "Gharbi",
                "prenom": "Yassine",
                "email": "y.gharbi.sud@ophta.ma",
                "role": "secretaire",
            },
        ],
    },
]


def seed_cabinets():
    db = SessionLocal()
    try:
        total_created = 0

        for data in CABINETS:
            # Vérifier si le cabinet existe déjà
            existing = db.query(CabinetMedical).filter(
                CabinetMedical.nom == data["nom"]
            ).first()

            if existing:
                print(f"Cabinet déjà existant : {data['nom']} — ignoré.")
                cabinet = existing
            else:
                cabinet = CabinetMedical(
                    nom=data["nom"],
                    adresse=data["adresse"],
                    telephone=data["telephone"],
                )
                db.add(cabinet)
                db.flush()  # Pour obtenir l'ID immédiatement
                print(f"\n✅ Cabinet créé : {cabinet.nom} (ID: {cabinet.id})")

            # Ajouter les médecins
            for doc in data["medecins"]:
                existing_user = db.query(User).filter(User.email == doc["email"]).first()
                if existing_user:
                    print(f"  Déjà existant : {doc['email']}")
                    continue

                user = User(
                    nom=doc["nom"],
                    prenom=doc["prenom"],
                    email=doc["email"],
                    password_hash=hash_password("password123"),
                    role=doc["role"],
                    specialite=doc.get("specialite"),
                    cabinet_id=str(cabinet.id),
                    is_active=True,
                )
                db.add(user)
                total_created += 1
                print(f"  ➕ Dr {doc['prenom']} {doc['nom']} ({doc['role']}) — {doc.get('specialite', '')}")

            # Ajouter le staff
            for staff in data["staff"]:
                existing_user = db.query(User).filter(User.email == staff["email"]).first()
                if existing_user:
                    print(f"  Déjà existant : {staff['email']}")
                    continue

                user = User(
                    nom=staff["nom"],
                    prenom=staff["prenom"],
                    email=staff["email"],
                    password_hash=hash_password("password123"),
                    role=staff["role"],
                    cabinet_id=str(cabinet.id),
                    is_active=True,
                )
                db.add(user)
                total_created += 1
                print(f"  ➕ {staff['role'].capitalize()} {staff['prenom']} {staff['nom']}")

        db.commit()
        print(f"\n🎉 Terminé : {total_created} utilisateur(s) ajouté(s).")

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur : {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_cabinets()
