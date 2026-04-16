# Cahier des Charges - SuiviBF

## Systeme de suivi post-consultation medecin-patient

**Version :** 1.0
**Date :** 04 Avril 2026
**Auteur :** OUEDRAOGO Abdoulaye
**Statut :** Valide

---

## 1. Contexte et problematique

### 1.1 Contexte

Au Burkina Faso, le systeme de sante fait face a un defi majeur : le suivi des patients apres leur consultation ou hospitalisation. Une fois sorti de l'etablissement de sante, le patient se retrouve sans lien structure avec son medecin traitant. Les consequences sont graves :

- Rendez-vous de suivi oublies ou ignores
- Complications non signalees a temps
- Traitements interrompus prematurement
- Calendriers de vaccination non respectes
- Rechutes evitables (tuberculose, paludisme grave, post-operatoire)

### 1.2 Problematique

Les systemes d'information hospitaliers existants gerent les dossiers medicaux sur les serveurs des hopitaux. Cependant, **aucun outil ne couvre la communication post-consultation** entre le medecin et son patient. Il n'existe pas de canal structure permettant :

- Au medecin de rappeler un patient pour son suivi
- Au patient de signaler rapidement une complication
- De suivre l'observance d'un traitement
- De communiquer sans partager de numeros personnels

### 1.3 Contraintes du contexte burkinabe

- Acces internet intermittent, surtout en zone rurale
- Beaucoup de patients n'ont pas de smartphone (necessite d'un fallback SMS)
- Faible litteratie numerique chez certains patients
- Langues locales (moore, dioula) en plus du francais
- Budget limite des etablissements de sante
- Les donnees medicales sensibles ne doivent PAS etre stockees en dehors des systemes hospitaliers

---

## 2. Objectifs du projet

### 2.1 Objectif general

Concevoir et developper une plateforme de suivi post-consultation qui facilite la communication entre medecins et patients au Burkina Faso, sans se substituer aux systemes d'information hospitaliers existants.

### 2.2 Objectifs specifiques

| # | Objectif | Indicateur de succes |
|---|----------|---------------------|
| O1 | Reduire le taux de rendez-vous de suivi manques | Taux de presence aux RDV >= 70% |
| O2 | Permettre une prise en charge rapide des complications | Delai moyen alerte → reponse medecin < 2h |
| O3 | Ameliorer l'observance des traitements | Taux de confirmation de prise >= 60% |
| O4 | Fournir un canal de communication securise medecin-patient | 100% des echanges chiffres, 0 numero perso expose |
| O5 | Fonctionner meme sans smartphone cote patient | Couverture SMS pour 100% des rappels critiques |
| O6 | Etre accessible en langues locales | Interface disponible en francais et moore |

---

## 3. Perimetre du projet

### 3.1 Dans le perimetre

- Application mobile patient (Flutter)
- Dashboard web medecin (React)
- Dashboard web administrateur (React, meme application, role different)
- Backend API REST (FastAPI)
- Systeme de notifications push et SMS
- Alertes temps reel par WebSocket
- Module de questionnaires de suivi

### 3.2 Hors perimetre

- Stockage de dossiers medicaux (diagnostics, resultats d'examens, imagerie)
- Teleconsultation video
- Prescription electronique
- Facturation / paiement
- Integration directe avec les SIH (systemes d'information hospitaliers) existants

### 3.3 Donnees stockees vs NON stockees

| Stocke dans SuiviBF | NON stocke (reste a l'hopital) |
|----------------------|-------------------------------|
| Nom, prenom, telephone du patient | Dossier medical complet |
| Dates de rendez-vous | Diagnostics |
| Messages medecin-patient | Resultats d'examens |
| Alertes de complication (texte libre) | Ordonnances detaillees |
| Reponses aux questionnaires de suivi | Imagerie medicale |
| Rappels de medicaments (nom + heure) | Antecedents complets |
| Photos envoyees par le patient | Groupe sanguin, allergies |

---

## 4. Utilisateurs cibles

### 4.1 Profils utilisateurs

| Profil | Description | Appareil | Competence numerique |
|--------|-------------|----------|---------------------|
| **Patient smartphone** | Patient disposant d'un smartphone Android | Mobile (Flutter) | Faible a moyenne |
| **Patient SMS** | Patient sans smartphone | Telephone basique | Minimale (SMS) |
| **Medecin** | Medecin generaliste ou specialiste en exercice | PC a l'hopital (Web) | Moyenne a elevee |
| **Admin** | Responsable informatique ou directeur de clinique | PC (Web) | Elevee |

### 4.2 Parcours utilisateur type

```
CONSULTATION A L'HOPITAL
        │
        ▼
Medecin genere un QR code de liaison
        │
        ▼
Patient scanne le QR → compte cree automatiquement
        │
        ▼
Medecin planifie : RDV J+7, J+30 + rappels medicaments
        │
        ▼
   ┌────┴────┐
   │         │
PATIENT    MEDECIN
   │         │
   ├─ Recoit rappels medicaments (push/SMS)
   ├─ Recoit rappel RDV J-2, J-1, Jour J
   ├─ Peut envoyer alerte complication
   ├─ Repond aux questionnaires de suivi
   ├─ Envoie photos si besoin
   │         │
   │         ├─ Voit alertes en temps reel
   │         ├─ Repond via messagerie securisee
   │         ├─ Voit patients ayant rate un RDV
   │         ├─ Consulte reponses questionnaires
   │         └─ Exporte statistiques
   │
   └─ Consultation suivante → cycle recommence
```

---

## 5. Specifications fonctionnelles

### 5.1 Module Patient (Application mobile Flutter)

#### F01 - Inscription par QR code
- **Description :** Le patient scanne un QR code genere par le medecin pour creer son compte et se lier a ce medecin.
- **Donnees saisies :** Nom, prenom, telephone, langue preferee
- **Verification :** OTP par SMS pour valider le numero
- **Regle :** Un patient peut etre suivi par plusieurs medecins

#### F02 - Rappels de consultation
- **Description :** Le patient recoit des notifications de rappel pour ses rendez-vous planifies.
- **Canaux :** Notification push (si app installee) + SMS (automatique si l'app n'a pas ete ouverte depuis 48h)
- **Timing :** J-2, J-1, Jour J (matin)
- **Action patient :** Confirmer / Reporter / Annuler

#### F03 - Alerte complication
- **Description :** Le patient peut signaler un probleme de sante en un clic avec 3 niveaux de gravite.
- **Niveaux :**
  - Info (question simple, non urgent)
  - Urgent (symptome inquietant, reponse souhaitee dans les heures)
  - Critique (urgence vitale potentielle, notification immediate)
- **Contenu :** Texte libre (max 500 caracteres) + photo optionnelle
- **Regle :** Alerte critique → notification push immediate + SMS au medecin

#### F04 - Rappels de prise de medicaments
- **Description :** Notifications a heures fixes pour rappeler la prise de medicaments.
- **Configuration :** Le medecin saisit : nom du medicament, frequence, heure(s), duree
- **Action patient :** Bouton "Pris" / "Oublie"
- **Regle :** Fonctionne en mode hors-ligne (notification locale)

#### F05 - Messagerie securisee
- **Description :** Canal de communication textuel entre le patient et son medecin.
- **Fonctionnalites :** Texte + photos + accusé de reception
- **Regle :** Aucun numero de telephone visible. Communication uniquement via l'app.
- **Regle :** Le medecin peut desactiver la messagerie pour un patient (cas d'abus)

#### F06 - Historique des rendez-vous
- **Description :** Le patient voit la liste de ses RDV passes et a venir.
- **Informations affichees :** Date, heure, medecin, statut (a venir / effectue / rate / annule)

#### F07 - Envoi de photos
- **Description :** Le patient peut prendre et envoyer des photos (plaie, eruption, gonflement) pour montrer l'evolution au medecin.
- **Regle :** Compression automatique avant envoi
- **Regle :** Photos supprimees du serveur apres 30 jours automatiquement
- **Regle :** Maximum 3 photos par message

#### F08 - Questionnaire de suivi automatique
- **Description :** Le patient recoit des questionnaires configures par le medecin a des dates precises.
- **Types de questions :** Oui/Non, echelle 1-10, texte libre, choix multiples
- **Exemples :**
  - "Comment evaluez-vous votre douleur ? (1-10)"
  - "Avez-vous eu de la fievre depuis la derniere consultation ?"
  - "La plaie cicatrise-t-elle bien ?"
- **Regle :** Rappel si non rempli apres 24h

#### F09 - Notation de la consultation
- **Description :** Le patient peut noter anonymement sa derniere consultation.
- **Format :** 1 a 5 etoiles + commentaire optionnel
- **Regle :** Strictement anonyme, le medecin ne voit que les statistiques agregees

#### F10 - Localisation centre de sante
- **Description :** Carte affichant les centres de sante les plus proches de la position du patient.
- **Source :** OpenStreetMap (pas de cle API requise)
- **Fonctionnalite :** Itineraire, distance, telephone du centre

#### F11 - Mode hors-ligne
- **Description :** Les rappels de medicaments et de RDV fonctionnent sans connexion internet.
- **Implementation :** SQLite local + notifications systeme planifiees
- **Synchronisation :** Automatique quand la connexion revient

#### F12 - Support multilingue
- **Description :** Interface disponible en francais et moore.
- **Implementation :** Fichiers de traduction i18n
- **Regle :** Choix de langue a l'inscription, modifiable dans les parametres

#### F13 - Mode sombre / clair
- **Description :** Theme visuel adaptatif selon la preference du patient ou le mode systeme.

---

### 5.2 Module Medecin (Dashboard web React)

#### F14 - Tableau de bord
- **Description :** Vue synthetique de tous les patients en suivi actif.
- **Indicateurs :**
  - Nombre de patients en suivi actif
  - Alertes en attente (par niveau)
  - RDV du jour / de la semaine
  - Patients ayant rate un RDV
  - Taux de reponse aux questionnaires
- **Graphiques :** Evolution des alertes, taux d'observance, RDV rates par semaine

#### F15 - Planification de rendez-vous
- **Description :** Le medecin peut planifier un ou plusieurs RDV de suivi pour un patient.
- **Fonctionnalite serie :** Planifier en un clic : J+7, J+30, J+90 (modeles configurables)
- **Notification automatique :** Le patient est prevenu immediatement

#### F16 - Alertes temps reel
- **Description :** Le medecin recoit les alertes de complication de ses patients en temps reel.
- **Implementation :** WebSocket (dashboard ouvert) + notification push navigateur + SMS (pour alertes critiques si dashboard ferme)
- **Actions :** Repondre, marquer comme traite, referer a un collegue

#### F17 - Patients a risque
- **Description :** Liste des patients necessitant une attention particuliere.
- **Criteres automatiques :**
  - RDV rate sans report
  - Aucune reponse a un questionnaire depuis X jours
  - Alerte non resolue depuis 24h
  - Observance medicamenteuse < 50%
- **Action :** Envoyer un rappel SMS manuel, appeler, referer

#### F18 - Modeles de suivi
- **Description :** Le medecin peut creer et reutiliser des modeles de suivi par pathologie.
- **Contenu d'un modele :**
  - Nom (ex: "Suivi post-operatoire standard")
  - Calendrier de RDV (J+3, J+7, J+15, J+30)
  - Questionnaires associes a chaque RDV
  - Rappels medicaments types
- **Modeles pre-configures :**
  - Post-operatoire general
  - Grossesse (suivi prenatal)
  - Diabete type 2
  - Tuberculose (DOTS)
  - Paludisme grave
  - Vaccination enfant (PEV Burkina)

#### F19 - Statistiques medecin
- **Description :** Tableau de bord analytique de l'activite de suivi.
- **Metriques :**
  - Taux de retour aux RDV (global + par pathologie)
  - Nombre de complications signalees (par mois)
  - Delai moyen de reponse aux alertes
  - Taux d'observance medicamenteuse
  - Nombre de patients en suivi actif / archives
- **Graphiques :** Courbes de tendance, barres comparatives par mois

#### F20 - Export CSV
- **Description :** Le medecin peut exporter ses donnees de suivi en CSV.
- **Donnees exportables :** Liste patients, historique RDV, statistiques, reponses questionnaires
- **Usage :** Rapports pour l'administration de l'hopital

#### F21 - Transfert de suivi
- **Description :** Le medecin peut transferer le suivi d'un patient a un collegue.
- **Cas d'usage :** Vacances, mutation, changement de service
- **Regle :** Le patient est notifie du transfert
- **Regle :** Le nouveau medecin voit l'historique des RDV et messages (pas les donnees medicales)

#### F22 - Generation QR code
- **Description :** Le medecin genere un QR code unique pour lier un nouveau patient.
- **Fonctionnement :** QR affiche a l'ecran ou imprime, valide pendant 15 minutes
- **Regle :** Un QR = un lien medecin-patient, usage unique

---

### 5.3 Module Administrateur (Dashboard web React)

#### F23 - Gestion des comptes medecins
- **Description :** L'admin peut creer, modifier, desactiver des comptes medecins.
- **Informations :** Nom, specialite, service, email, telephone

#### F24 - Statistiques globales etablissement
- **Description :** Vue d'ensemble de l'utilisation de SuiviBF dans l'etablissement.
- **Metriques :**
  - Nombre total de patients en suivi
  - Nombre de medecins actifs
  - Taux global de retour aux RDV
  - Alertes critiques non traitees
  - Classement des medecins par taux de suivi (anonymise possible)
- **Graphiques :** Tendances mensuelles, comparaison par service

#### F25 - Campagnes de rappel
- **Description :** L'admin peut lancer des campagnes de rappel groupees.
- **Cas d'usage :**
  - Campagne de vaccination (rappel a tous les parents d'enfants de 0-5 ans)
  - Campagne de depistage (diabete, hypertension)
  - Rappel saisonnier (chimioprevention paludisme avant saison des pluies)
- **Configuration :** Message, cible (age, sexe, derniere visite), canal (push + SMS), date

---

## 6. Specifications non fonctionnelles

### 6.1 Performance

| Critere | Objectif |
|---------|----------|
| Temps de chargement dashboard | < 2 secondes |
| Temps de reponse API | < 500 ms (95e percentile) |
| Delai notification push | < 5 secondes |
| Delai envoi SMS | < 30 secondes |
| Connexions WebSocket simultanees | 500 minimum |

### 6.2 Securite

| Mesure | Detail |
|--------|--------|
| Authentification | JWT + refresh token (medecin/admin), OTP SMS (patient) |
| Chiffrement transit | HTTPS/TLS 1.3 obligatoire |
| Chiffrement messages | Chiffrement cote serveur (AES-256) |
| Mots de passe | Hashage bcrypt, minimum 8 caracteres |
| Sessions | Expiration 24h medecin, 30j patient (mobile) |
| Photos | Suppression automatique apres 30 jours |
| RGPD / protection donnees | Droit de suppression : le patient peut supprimer son compte et toutes ses donnees |
| Logs | Acces aux donnees patients traces (audit trail) |

### 6.3 Disponibilite

| Critere | Objectif |
|---------|----------|
| Uptime | 99.5% |
| Backup base de donnees | Journalier, retention 30 jours |
| Mode degradation | SMS fonctionne meme si l'app est indisponible |

### 6.4 Compatibilite

| Plateforme | Version minimum |
|------------|----------------|
| Android | 8.0 (API 26) |
| iOS | 14.0 (optionnel, phase 2) |
| Navigateurs web | Chrome 90+, Firefox 90+, Edge 90+ |
| Taille APK | < 30 MB |

### 6.5 Accessibilite

- Taille de police minimum 16sp sur mobile
- Contrastes WCAG AA
- Bouton d'alerte complication toujours visible et accessible en 1 tap
- Interface simplifiee pour patients a faible litteratie numerique

---

## 7. Architecture technique

### 7.1 Vue d'ensemble

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  App Patient     │     │    Backend API    │     │ Dashboard Web   │
│  Flutter         │◄───►│    FastAPI        │◄───►│ React           │
│  Android         │     │                  │     │ Medecin + Admin │
│  SQLite (local)  │     │  PostgreSQL      │     │                 │
└────────┬────────┘     │  WebSocket       │     └─────────────────┘
         │              │  JWT Auth        │
         │              └───────┬──────────┘
         │                      │
    ┌────▼────┐          ┌──────▼──────┐
    │  FCM    │          │  SMS API    │
    │  Push   │          │  Orange BF  │
    └─────────┘          └─────────────┘
```

### 7.2 Stack technique

| Composant | Technologie | Justification |
|-----------|-------------|---------------|
| Mobile patient | Flutter 3 + Dart | Cross-platform, performant, offline-first |
| Dashboard web | React 19 + TypeScript + Tailwind CSS + Recharts | Moderne, reactif, dark theme |
| Backend API | FastAPI (Python 3.10+) | Async, performant, documentation auto (Swagger) |
| Base de donnees | PostgreSQL 15 | Robuste, relationnelle, requetes complexes |
| Temps reel | WebSocket (FastAPI) | Alertes instantanees |
| Cache | Redis | Sessions, rate limiting, file d'attente SMS |
| Push notifications | Firebase Cloud Messaging (FCM) | Gratuit, fiable sur Android |
| SMS | API Orange BF / Twilio (fallback) | Couverture locale |
| Stockage photos | S3-compatible (MinIO self-hosted) | Pas de cloud externe pour les photos |
| Auth | JWT + bcrypt + OTP SMS | Securise, adapte mobile |
| CI/CD | GitHub Actions | Automatisation tests et deploiement |
| Conteneurisation | Docker + Docker Compose | Deploiement reproductible |

### 7.3 Modele de donnees

```
┌──────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   Patient     │     │   Medecin        │     │   Admin          │
├──────────────┤     ├──────────────────┤     ├──────────────────┤
│ id (PK)       │     │ id (PK)          │     │ id (PK)          │
│ nom           │     │ nom              │     │ nom              │
│ prenom        │     │ prenom           │     │ email            │
│ telephone     │     │ specialite       │     │ mot_de_passe     │
│ langue        │     │ service          │     │ etablissement_id │
│ fcm_token     │     │ email            │     └──────────────────┘
│ date_creation │     │ telephone        │
│ actif         │     │ mot_de_passe     │
└──────┬───────┘     │ etablissement_id │
       │              └──────┬───────────┘
       │                     │
       │    ┌────────────────┤
       │    │                │
       ▼    ▼                │
┌──────────────────┐         │
│  Liaison         │         │
│  medecin_patient │         │
├──────────────────┤         │
│ id (PK)          │         │
│ patient_id (FK)  │         │
│ medecin_id (FK)  │         │
│ date_liaison     │         │
│ actif            │         │
└──────┬───────────┘         │
       │                     │
       ▼                     │
┌──────────────────┐    ┌────▼─────────────┐
│  RendezVous      │    │  ModeleSuivi     │
├──────────────────┤    ├──────────────────┤
│ id (PK)          │    │ id (PK)          │
│ patient_id (FK)  │    │ medecin_id (FK)  │
│ medecin_id (FK)  │    │ nom              │
│ date_heure       │    │ description      │
│ statut           │    │ rdv_planning     │  ← JSON
│ rappel_envoye    │    │ questionnaires   │  ← JSON
│ modele_id (FK)   │    │ rappels_medic    │  ← JSON
└──────────────────┘    └──────────────────┘

┌──────────────────┐    ┌──────────────────┐
│  Alerte          │    │  Message         │
├──────────────────┤    ├──────────────────┤
│ id (PK)          │    │ id (PK)          │
│ patient_id (FK)  │    │ liaison_id (FK)  │
│ medecin_id (FK)  │    │ auteur_type      │  ← 'patient'/'medecin'
│ niveau           │    │ auteur_id        │
│ contenu          │    │ contenu          │
│ photo_url        │    │ photo_url        │
│ statut           │    │ lu               │
│ date_creation    │    │ date_creation    │
│ date_traitement  │    └──────────────────┘
└──────────────────┘

┌──────────────────┐    ┌──────────────────┐
│  RappelMedicament│    │  Questionnaire   │
├──────────────────┤    ├──────────────────┤
│ id (PK)          │    │ id (PK)          │
│ patient_id (FK)  │    │ patient_id (FK)  │
│ medecin_id (FK)  │    │ medecin_id (FK)  │
│ nom_medicament   │    │ modele_id (FK)   │
│ frequence        │    │ questions        │  ← JSON
│ heures           │  ← JSON              │
│ date_debut       │    │ reponses         │  ← JSON
│ date_fin         │    │ date_envoi       │
│ actif            │    │ date_reponse     │
└──────────────────┘    │ statut           │
                        └──────────────────┘

┌──────────────────┐    ┌──────────────────┐
│  Notation        │    │  Campagne        │
├──────────────────┤    ├──────────────────┤
│ id (PK)          │    │ id (PK)          │
│ rdv_id (FK)      │    │ admin_id (FK)    │
│ note (1-5)       │    │ titre            │
│ commentaire      │    │ message          │
│ date_creation    │    │ cible_criteres   │  ← JSON
└──────────────────┘    │ canal            │
                        │ date_envoi       │
┌──────────────────┐    │ statut           │
│  Etablissement   │    │ nb_envoyes       │
├──────────────────┤    └──────────────────┘
│ id (PK)          │
│ nom              │
│ type             │  ← 'hopital'/'clinique'/'csps'
│ adresse          │
│ telephone        │
│ latitude         │
│ longitude        │
└──────────────────┘
```

---

## 8. Interfaces utilisateur

### 8.1 Application mobile patient

| Ecran | Elements |
|-------|---------|
| **Splash** | Logo SuiviBF, chargement |
| **Inscription** | Scan QR code → saisie nom/prenom/telephone → verification OTP |
| **Accueil** | Prochain RDV en gros, bouton alerte complication (rouge, toujours visible), rappels medicaments du jour |
| **Mes rendez-vous** | Liste chronologique, filtre (a venir / passes / rates), actions confirmer/reporter |
| **Alerte** | Selection niveau (3 boutons couleur), texte libre, bouton photo, bouton envoyer |
| **Medicaments** | Liste des medicaments en cours, heure de prise, bouton "Pris" / "Oublie" |
| **Messages** | Conversation avec chaque medecin, envoi texte + photo |
| **Questionnaires** | Liste des questionnaires a remplir, formulaire dynamique |
| **Carte** | Carte OSM avec centres de sante proches, itineraire |
| **Profil** | Nom, telephone, langue, theme, deconnexion, suppression compte |

### 8.2 Dashboard web medecin

| Page | Elements |
|------|---------|
| **Tableau de bord** | KPIs (patients actifs, alertes, RDV jour), graphiques tendance, patients a risque |
| **Mes patients** | Liste avec recherche, filtre par statut, derniere activite, alertes en cours |
| **Patient detail** | Historique RDV, messages, alertes, reponses questionnaires, observance medicaments |
| **Planifier RDV** | Calendrier, selection patient, modele de suivi, RDV en serie |
| **Alertes** | Liste temps reel, filtre par niveau, actions (repondre, traiter, referer) |
| **Modeles de suivi** | CRUD modeles, configuration questionnaires et calendrier RDV |
| **Statistiques** | Graphiques Recharts, filtres par periode, export CSV |
| **QR Code** | Generation QR pour lier un patient, impression |

### 8.3 Dashboard web admin

| Page | Elements |
|------|---------|
| **Vue globale** | KPIs etablissement, graphiques, alertes critiques |
| **Medecins** | CRUD comptes, statistiques par medecin |
| **Campagnes** | Creation, ciblage, planification, suivi envois |
| **Parametres** | Configuration etablissement, modeles par defaut |

### 8.4 Charte graphique

| Element | Valeur |
|---------|--------|
| Couleur principale | `#10B981` (vert emeraude - sante) |
| Couleur urgence | `#EF4444` (rouge) |
| Couleur alerte | `#F59E0B` (orange) |
| Couleur info | `#3B82F6` (bleu) |
| Fond sombre | `#0A0F1A` |
| Fond carte | `#111827` |
| Police | Inter (web), systeme (mobile) |
| Coins arrondis | 12px (cartes), 8px (boutons) |

---

## 9. Plan de realisation

### Phase 1 - MVP (Semaines 1-4)

**Backend :**
- [ ] Setup FastAPI + PostgreSQL + Docker Compose
- [ ] Modele de donnees + migrations (Alembic)
- [ ] Auth JWT (medecin) + OTP SMS (patient)
- [ ] CRUD patients, medecins, liaisons
- [ ] CRUD rendez-vous + rappels
- [ ] Alertes (creation + liste + statut)
- [ ] Messagerie (envoi + reception + historique)
- [ ] WebSocket pour alertes temps reel
- [ ] Tests unitaires + integration

**Frontend web (medecin) :**
- [ ] Setup React + TypeScript + Tailwind
- [ ] Auth (login medecin)
- [ ] Tableau de bord avec KPIs
- [ ] Liste patients + detail
- [ ] Planification RDV
- [ ] Alertes temps reel
- [ ] Messagerie
- [ ] Generation QR code

**Mobile (patient) :**
- [ ] Setup Flutter + architecture
- [ ] Inscription par QR code + OTP
- [ ] Ecran d'accueil (prochain RDV + bouton alerte)
- [ ] Liste RDV + confirmer/reporter
- [ ] Alerte complication (3 niveaux + photo)
- [ ] Messagerie
- [ ] Rappels medicaments (notifications locales)
- [ ] Mode hors-ligne (SQLite)

### Phase 2 - Fonctionnalites avancees (Semaines 5-6)

- [ ] Questionnaires de suivi dynamiques
- [ ] Modeles de suivi (CRUD + pre-configures)
- [ ] Statistiques medecin (graphiques Recharts)
- [ ] Export CSV
- [ ] Transfert de suivi entre medecins
- [ ] Notation anonyme des consultations
- [ ] Carte centres de sante (OpenStreetMap)
- [ ] Fallback SMS automatique
- [ ] Support moore (i18n)

### Phase 3 - Administration (Semaine 7)

- [ ] Dashboard admin
- [ ] Gestion comptes medecins
- [ ] Statistiques etablissement
- [ ] Campagnes de rappel groupees
- [ ] Mode sombre / clair

### Phase 4 - Production (Semaine 8)

- [ ] Tests end-to-end
- [ ] Optimisation performance
- [ ] Documentation API (Swagger)
- [ ] Docker Compose production
- [ ] CI/CD GitHub Actions
- [ ] README complets

---

## 10. Livrables

| # | Livrable | Format |
|---|----------|--------|
| L1 | Cahier des charges | Markdown (ce document) |
| L2 | Code source backend | Python (FastAPI) + Docker |
| L3 | Code source frontend web | React + TypeScript |
| L4 | Code source mobile | Flutter + Dart |
| L5 | Documentation API | Swagger auto-generee |
| L6 | README par composant | Markdown |
| L7 | Tests automatises | pytest (backend) + widget tests (Flutter) |
| L8 | Docker Compose | Deploiement en un clic |

---

## 11. Risques et mitigations

| Risque | Impact | Probabilite | Mitigation |
|--------|--------|-------------|------------|
| Patient n'a pas de smartphone | Eleve | Forte | Fallback SMS pour tous les rappels critiques |
| Connexion internet instable | Moyen | Forte | Mode hors-ligne Flutter + SQLite + sync auto |
| Medecin ne consulte pas le dashboard | Eleve | Moyenne | Alertes critiques par SMS au medecin aussi |
| Abus du systeme de messagerie | Faible | Faible | Medecin peut desactiver messagerie par patient |
| Cout des SMS | Moyen | Moyenne | SMS uniquement en fallback, push en priorite |
| Adoption faible | Eleve | Moyenne | UX ultra-simple, inscription en 30 secondes par QR |

---

**Fin du cahier des charges**
