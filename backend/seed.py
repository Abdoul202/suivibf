"""Seed script: creates admin + demo data."""

import asyncio
from datetime import datetime, timedelta, timezone, date

from sqlalchemy import select

from app.database import engine, async_session, Base
from app.auth.security import hash_password
from app.models import (
    Etablissement, Medecin, Patient, LiaisonMedecinPatient,
    RendezVous, Alerte, Message, RappelMedicament,
    Questionnaire, ModeleSuivi, Notation, Campagne,
)

NOW = datetime.now(timezone.utc)


async def seed():
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        # Check if already seeded
        existing = await db.execute(select(Medecin).where(Medecin.email == "admin@suivibf.bf"))
        if existing.scalar_one_or_none():
            print("Database already seeded.")
            return

        # --- Etablissements ---
        chu_yalgado = Etablissement(nom="CHU Yalgado Ouedraogo", type="hopital", adresse="Ouagadougou", telephone="+22625306420")
        csps_sig = Etablissement(nom="CSPS de Sig-Noghin", type="csps", adresse="Sig-Noghin, Ouagadougou")
        clinique_suka = Etablissement(nom="Clinique Suka", type="clinique", adresse="Ouaga 2000", telephone="+22625374100")
        db.add_all([chu_yalgado, csps_sig, clinique_suka])
        await db.flush()

        # --- Admin ---
        admin = Medecin(
            nom="Ouedraogo", prenom="Abdoul", specialite="Administrateur",
            service="Direction", email="admin@suivibf.bf",
            password_hash=hash_password("admin123"),
            telephone="+22670000001", etablissement_id=chu_yalgado.id,
            role="admin",
        )
        db.add(admin)
        await db.flush()

        # --- Medecins ---
        dr_kone = Medecin(
            nom="Kone", prenom="Ibrahim", specialite="Pediatrie",
            service="Pediatrie", email="kone@suivibf.bf",
            password_hash=hash_password("medecin123"),
            telephone="+22670000002", etablissement_id=chu_yalgado.id,
        )
        dr_traore = Medecin(
            nom="Traore", prenom="Fatimata", specialite="Gynecologie",
            service="Maternite", email="traore@suivibf.bf",
            password_hash=hash_password("medecin123"),
            telephone="+22670000003", etablissement_id=csps_sig.id,
        )
        db.add_all([dr_kone, dr_traore])
        await db.flush()

        # --- Patients ---
        patients_data = [
            ("Sawadogo", "Aminata", "+22676010101", "fr"),
            ("Ouedraogo", "Moussa", "+22676020202", "moore"),
            ("Kabore", "Fatoumata", "+22676030303", "fr"),
            ("Zongo", "Adama", "+22676040404", "fr"),
            ("Compaore", "Awa", "+22676050505", "moore"),
        ]
        patients = []
        for nom, prenom, tel, langue in patients_data:
            p = Patient(nom=nom, prenom=prenom, telephone=tel, langue=langue)
            db.add(p)
            patients.append(p)
        await db.flush()

        # --- Liaisons (admin linked to all patients) ---
        for p in patients:
            db.add(LiaisonMedecinPatient(patient_id=p.id, medecin_id=admin.id))
        # Dr Kone linked to first 3
        for p in patients[:3]:
            db.add(LiaisonMedecinPatient(patient_id=p.id, medecin_id=dr_kone.id))
        await db.flush()

        # --- Rendez-vous ---
        rdv1 = RendezVous(patient_id=patients[0].id, medecin_id=admin.id,
                          date_heure=NOW + timedelta(hours=2), motif="Controle post-operatoire J+7")
        rdv2 = RendezVous(patient_id=patients[1].id, medecin_id=admin.id,
                          date_heure=NOW + timedelta(days=1), motif="Suivi vaccination")
        rdv3 = RendezVous(patient_id=patients[2].id, medecin_id=admin.id,
                          date_heure=NOW - timedelta(days=2), motif="Controle tension", statut="effectue")
        rdv4 = RendezVous(patient_id=patients[3].id, medecin_id=admin.id,
                          date_heure=NOW - timedelta(days=5), motif="Bilan sanguin", statut="rate")
        db.add_all([rdv1, rdv2, rdv3, rdv4])
        await db.flush()

        # --- Alertes ---
        db.add(Alerte(patient_id=patients[0].id, medecin_id=admin.id,
                      niveau="critique", contenu="Fievre elevee 40°C et douleurs abdominales depuis ce matin"))
        db.add(Alerte(patient_id=patients[1].id, medecin_id=admin.id,
                      niveau="urgent", contenu="Reaction cutanee apres prise de medicament"))
        db.add(Alerte(patient_id=patients[2].id, medecin_id=admin.id,
                      niveau="info", contenu="Le patient signale des maux de tete legers"))

        # --- Messages ---
        liaison_res = await db.execute(
            select(LiaisonMedecinPatient).where(
                LiaisonMedecinPatient.patient_id == patients[0].id,
                LiaisonMedecinPatient.medecin_id == admin.id,
            )
        )
        liaison = liaison_res.scalar_one()
        db.add(Message(liaison_id=liaison.id, auteur_type="patient", auteur_id=patients[0].id,
                       contenu="Bonjour Docteur, j'ai encore mal au ventre depuis hier soir"))
        db.add(Message(liaison_id=liaison.id, auteur_type="medecin", auteur_id=admin.id,
                       contenu="Bonjour Aminata, prenez du Paracetamol 500mg et revenez demain si ca persiste"))
        db.add(Message(liaison_id=liaison.id, auteur_type="patient", auteur_id=patients[0].id,
                       contenu="D'accord merci Docteur"))

        # --- Rappels medicaments ---
        db.add(RappelMedicament(
            patient_id=patients[0].id, medecin_id=admin.id,
            nom_medicament="Paracetamol 500mg", frequence="3x/j",
            heures=["08:00", "14:00", "20:00"],
            date_debut=date.today(), date_fin=date.today() + timedelta(days=7),
        ))
        db.add(RappelMedicament(
            patient_id=patients[1].id, medecin_id=admin.id,
            nom_medicament="Amoxicilline 250mg", frequence="2x/j",
            heures=["08:00", "20:00"],
            date_debut=date.today(), date_fin=date.today() + timedelta(days=5),
        ))

        # --- Questionnaire ---
        db.add(Questionnaire(
            patient_id=patients[0].id, medecin_id=admin.id,
            titre="Suivi post-operatoire J+7",
            questions=[
                {"id": 1, "texte": "Avez-vous de la fievre ?", "type": "oui_non"},
                {"id": 2, "texte": "Niveau de douleur (1-10) ?", "type": "echelle"},
                {"id": 3, "texte": "Decrivez votre etat general", "type": "texte"},
            ],
        ))
        db.add(Questionnaire(
            patient_id=patients[2].id, medecin_id=admin.id,
            titre="Controle tension arterielle",
            questions=[
                {"id": 1, "texte": "Avez-vous pris vos medicaments ?", "type": "oui_non"},
                {"id": 2, "texte": "Votre tension ce matin ?", "type": "texte"},
            ],
            reponses={"1": True, "2": "13/8"},
            statut="rempli", date_reponse=NOW - timedelta(days=1),
        ))

        # --- Modeles suivi pre-configures (F18) ---
        modeles = [
            ModeleSuivi(
                medecin_id=None, nom="Post-chirurgie standard",
                description="Protocole de suivi apres intervention chirurgicale",
                rdv_planning=[
                    {"jour": 3, "motif": "Controle pansement J+3"},
                    {"jour": 7, "motif": "Controle J+7"},
                    {"jour": 15, "motif": "Retrait fils / controle J+15"},
                    {"jour": 30, "motif": "Controle J+30"},
                ],
                questionnaires=[
                    {"jour": 7, "titre": "Etat post-op J+7", "questions": [
                        {"id": 1, "texte": "Evaluez votre douleur (1-10)", "type": "echelle"},
                        {"id": 2, "texte": "Avez-vous de la fievre ?", "type": "oui_non"},
                        {"id": 3, "texte": "La plaie cicatrise-t-elle bien ?", "type": "oui_non"},
                    ]},
                ],
                rappels_medicaments=[
                    {"nom": "Paracetamol 500mg", "frequence": "3x/j", "heures": ["08:00", "14:00", "20:00"], "duree_jours": 7},
                    {"nom": "Amoxicilline 500mg", "frequence": "2x/j", "heures": ["08:00", "20:00"], "duree_jours": 5},
                ],
            ),
            ModeleSuivi(
                medecin_id=None, nom="Suivi grossesse (prenatal)",
                description="Calendrier de suivi prenatal selon les recommandations OMS",
                rdv_planning=[
                    {"jour": 0, "motif": "1ere consultation prenatale"},
                    {"jour": 30, "motif": "2eme consultation prenatale"},
                    {"jour": 60, "motif": "3eme consultation + echographie"},
                    {"jour": 90, "motif": "4eme consultation prenatale"},
                    {"jour": 120, "motif": "Consultation pre-accouchement"},
                ],
                questionnaires=[
                    {"jour": 30, "titre": "Suivi grossesse mensuel", "questions": [
                        {"id": 1, "texte": "Avez-vous des nausees ?", "type": "oui_non"},
                        {"id": 2, "texte": "Mouvements du bebe ressentis ?", "type": "oui_non"},
                        {"id": 3, "texte": "Douleurs ou saignements ?", "type": "oui_non"},
                    ]},
                ],
                rappels_medicaments=[
                    {"nom": "Acide folique", "frequence": "1x/j", "heures": ["08:00"], "duree_jours": 90},
                    {"nom": "Fer + acide folique", "frequence": "1x/j", "heures": ["12:00"], "duree_jours": 180},
                ],
            ),
            ModeleSuivi(
                medecin_id=None, nom="Diabete type 2",
                description="Suivi du diabete de type 2 avec controle glycemique regulier",
                rdv_planning=[
                    {"jour": 30, "motif": "Controle glycemie + tension"},
                    {"jour": 90, "motif": "Bilan HbA1c trimestriel"},
                    {"jour": 180, "motif": "Bilan complet semestriel"},
                ],
                questionnaires=[
                    {"jour": 30, "titre": "Auto-surveillance diabete", "questions": [
                        {"id": 1, "texte": "Glycemie a jeun ce matin ?", "type": "texte"},
                        {"id": 2, "texte": "Respectez-vous le regime alimentaire ?", "type": "oui_non"},
                        {"id": 3, "texte": "Activite physique cette semaine ?", "type": "choix", "options": ["Aucune", "1-2x", "3x+"]},
                    ]},
                ],
                rappels_medicaments=[
                    {"nom": "Metformine 500mg", "frequence": "2x/j", "heures": ["08:00", "20:00"], "duree_jours": 90},
                ],
            ),
            ModeleSuivi(
                medecin_id=None, nom="Tuberculose (DOTS)",
                description="Protocole DOTS - traitement sous observation directe de la tuberculose",
                rdv_planning=[
                    {"jour": 14, "motif": "Controle J+14 - debut phase intensive"},
                    {"jour": 60, "motif": "Fin phase intensive - bilan crachats"},
                    {"jour": 120, "motif": "Mi-parcours phase continuation"},
                    {"jour": 180, "motif": "Fin traitement - bilan final"},
                ],
                questionnaires=[
                    {"jour": 14, "titre": "Tolerance traitement TB", "questions": [
                        {"id": 1, "texte": "Nausees ou vomissements ?", "type": "oui_non"},
                        {"id": 2, "texte": "Jaunisse (yeux jaunes) ?", "type": "oui_non"},
                        {"id": 3, "texte": "Fourmillements mains/pieds ?", "type": "oui_non"},
                    ]},
                ],
                rappels_medicaments=[
                    {"nom": "RHZE (quadritherapie)", "frequence": "1x/j", "heures": ["07:00"], "duree_jours": 60},
                    {"nom": "RH (bitherapie)", "frequence": "1x/j", "heures": ["07:00"], "duree_jours": 120},
                ],
            ),
            ModeleSuivi(
                medecin_id=None, nom="Paludisme grave",
                description="Suivi post-hospitalisation pour paludisme grave",
                rdv_planning=[
                    {"jour": 3, "motif": "Controle J+3 - parasitemie"},
                    {"jour": 7, "motif": "Controle J+7"},
                    {"jour": 28, "motif": "Controle J+28 - guerison"},
                ],
                questionnaires=[
                    {"jour": 3, "titre": "Evolution paludisme", "questions": [
                        {"id": 1, "texte": "Avez-vous encore de la fievre ?", "type": "oui_non"},
                        {"id": 2, "texte": "Maux de tete ?", "type": "oui_non"},
                        {"id": 3, "texte": "Pouvez-vous manger normalement ?", "type": "oui_non"},
                    ]},
                ],
                rappels_medicaments=[
                    {"nom": "ACT (Artemether-Lumefantrine)", "frequence": "2x/j", "heures": ["08:00", "20:00"], "duree_jours": 3},
                ],
            ),
            ModeleSuivi(
                medecin_id=None, nom="Vaccination enfant (PEV Burkina)",
                description="Programme Elargi de Vaccination - calendrier burkinabe",
                rdv_planning=[
                    {"jour": 0, "motif": "BCG + Polio 0 (naissance)"},
                    {"jour": 42, "motif": "Penta 1 + Polio 1 + Rotavirus 1 (6 sem.)"},
                    {"jour": 70, "motif": "Penta 2 + Polio 2 + Rotavirus 2 (10 sem.)"},
                    {"jour": 98, "motif": "Penta 3 + Polio 3 + Rotavirus 3 (14 sem.)"},
                    {"jour": 270, "motif": "Rougeole + Fievre jaune (9 mois)"},
                ],
                questionnaires=[],
                rappels_medicaments=[],
            ),
        ]
        db.add_all(modeles)

        # --- Notation ---
        db.add(Notation(rdv_id=rdv3.id, note=4, commentaire="Bon suivi, docteur a l'ecoute"))

        # --- Campagne ---
        db.add(Campagne(
            admin_id=admin.id, titre="Rappel vaccination enfants",
            message="Cher(e) parent, n'oubliez pas le rappel vaccinal de votre enfant. Contactez votre CSPS.",
            cible_criteres={"age_max": 5}, canal="push_sms", statut="brouillon",
        ))

        await db.commit()
        print("Seed complete!")
        print()
        print("=== COMPTES PAR DEFAUT ===")
        print("Admin:    admin@suivibf.bf    / admin123")
        print("Medecin:  kone@suivibf.bf     / medecin123")
        print("Medecin:  traore@suivibf.bf   / medecin123")
        print()
        print(f"  {len(patients)} patients, 4 RDV, 3 alertes, 3 messages,")
        print(f"  2 rappels, 2 questionnaires, 1 modele, 1 notation, 1 campagne")


if __name__ == "__main__":
    asyncio.run(seed())
