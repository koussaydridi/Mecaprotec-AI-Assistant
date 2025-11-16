📝Mecaprotec AI Assistant

Mecaprotec AI Assistant est une application mobile intelligente développée en Flutter, propulsée par un backend performant en FastAPI, et intégrant les capacités avancées de raisonnement de Mistral AI.
Elle est conçue pour répondre aux besoins critiques de l’entreprise Mecaprotec Aero, spécialisée dans la production industrielle, l’aéronautique et la gestion de stock.

L’objectif principal du projet est de fournir une solution mobile puissante, rapide et fiable permettant :

d’analyser les données de production en temps réel,

de consulter et comprendre les anomalies,

de suivre les rendements des opérateurs,

d’interroger la base de données avec des questions naturelles,

d’obtenir des réponses SQL précises et instantanées.

🔍 Fonctionnement de l’IA

L’application intègre un module d’intelligence artificielle qui transforme automatiquement toute question utilisateur en requête SQL exacte, basée sur les tables opérationnelles de Mecaprotec Aero.

Le prompt IA spécialisé est conçu pour convertir n’importe quelle question en commande SQL en respectant strictement les colonnes de trois tables essentielles :

📂 1. Table Bippage – Suivi de production en atelier

Colonnes :
GROF, ORFA, ARTI, DESI, QTE, DORDRE, GAMM, CLNT_CODE, CLNT_NOM, PHASE, POST, RKP, GF, DOC_GF, NORM, DOC_NORM, AFFA, SCAN_CDE, DT_CDE, OU, GRILLE, MACH, MACH_LIB, QUI, QUAND, DT_BIPPAGE, ORDRE, NBJ_T0, DOSSIER, DT_CONFIRMEE, LONGUEUR, PRIORITE

Contient les données essentielles de fabrication : quantités produites, ordres, postes, opérateurs, machines, dates et priorités.

📂 2. Table anomalies – Suivi qualité

Colonnes :
grof, type, phase, operateur, details, Date, DT_Jalon, Ano

Regroupe toutes les anomalies détectées durant les processus de production.

📂 3. Table Rendement – Performance des opérateurs

Colonnes :
QUI, DATE, DORDRE, CATEGORIE, OBJECTIF, QTE_TOTALE, Note

Permet de suivre la productivité, l'atteinte des objectifs et la performance individuelle.

🧠 Rôle du Prompt IA SQL

L'application utilise ce prompt avancé :

Convertis une question utilisateur en requête SQL basée sur les tables Bippage, anomalies et Rendement.
Respecte exactement les noms de colonnes.
Utilise des jointures si nécessaire.
Retourne seulement la requête SQL.
Si la demande est floue : "Donne un question claire".

Grâce à ce moteur, un utilisateur peut poser une question simple comme :

"Donne-moi les anomalies du poste 210 aujourd’hui"

"Quelle quantité a été produite pour le GROF 202575 ?"

"Quel opérateur a le meilleur rendement cette semaine ?"

Et l’IA génère automatiquement la requête SQL correcte, sécurisée et exécutable.

📱 Application Flutter – Côté Mobile

L’application mobile offre :

✔️ Interface moderne et ergonomique
✔️ Chat IA intelligent intégré
✔️ Historique des conversations
✔️ Résultats SQL formatés et lisibles
✔️ Accès sécurisé (API Key, tokens)
✔️ Fonctionnement rapide et fiable

L’utilisateur peut dialoguer naturellement avec l’IA comme avec un expert métier.

⚙️ FastAPI – Côté Serveur

Le backend assure :

la communication avec Mistral AI

la transformation IA → SQL

la connexion à la base de données

l’exécution sécurisée des requêtes SQL

la normalisation et le renvoi des résultats

la gestion des logs et erreurs

des endpoints modulaires et performants

Le code est optimisé pour la scalabilité, la sécurité et la rapidité.