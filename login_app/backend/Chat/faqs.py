# 1. Base FAQ intelligente
faq = [
    {
        "question": "Quels sont les clients avec des commandes en cours ?",
        "sql": "SELECT DISTINCT CLNT_CODE, CLNT_NOM FROM Bippage WHERE DT_CONFIRMEE IS NULL"
    },
    {
        "question": "Donne-moi la quantité totale produite par article.",
        "sql": "SELECT ARTI, SUM(QTE) AS total_quantite FROM Bippage GROUP BY ARTI"
    },
    {
        "question": "Donne-moi la quantité totale produite pour l'article {ARTI}.",
        "sql": "SELECT ARTI, SUM(QTE) AS total_quantite FROM Bippage WHERE ARTI = '{ARTI}' GROUP BY ARTI",
        "params": ["ARTI"]
    },

    {
        "question": "Donne-moi la quantité totale par GROF.",
        "sql": "SELECT GROF, SUM(QTE) AS total_quantite FROM Bippage GROUP BY GROF"
    },
    {
        "question": "Quels ordres sont programmés pour la machine {machine} ?",
        "sql": "SELECT ORDRE, MACH, MACH_LIB, QTE FROM Bippage WHERE MACH = '{machine}'",
        "params": ["machine"]
    },
    {
        "question": "Quels sont les dossiers associés au client {name_client} ?",
        "sql": "SELECT DISTINCT CLNT_NOM, DOSSIER FROM Bippage WHERE CLNT_NOM LIKE '{name_client}%'",
        "params": ["name_client"]
    },
    {
        "question": "Montre-moi les enregistrements avec une priorité élevée.",
        "sql": "SELECT * FROM Bippage WHERE PRIORITE >= 90 ORDER BY PRIORITE DESC"
    },
    {
        "question": "Quels postes sont affectés à la phase {n_phase} ?",
        "sql": "SELECT DISTINCT POST FROM Bippage WHERE PHASE = '{n_phase}'",
        "params": ["n_phase"]
    },
    {
        "question": "Quelle est la date de dernière bipage par client ?",
        "sql": "SELECT CLNT_NOM, MAX(DT_BIPPAGE) AS derniere_bippage FROM Bippage GROUP BY CLNT_NOM"
    },
    {
        "question": "Quels documents de gamme sont utilisés ?",
        "sql": "SELECT DISTINCT DOC_GF FROM Bippage WHERE DOC_GF IS NOT NULL"
    },
    {
        "question": "Liste les articles avec une norme associée.",
        "sql": "SELECT DISTINCT ARTI, NORM FROM Bippage WHERE NORM IS NOT NULL"
    },
    {
        "question": "Quels utilisateurs ont confirmé des opérations ?",
        "sql": "SELECT DISTINCT QUI FROM Bippage WHERE DT_CONFIRMEE IS NOT NULL"
    },
    {
        "question": "Combien d'opérations ont été faites sur chaque machine ?",
        "sql": "SELECT MACH, COUNT(*) AS nb_operations FROM Bippage GROUP BY MACH"
    },
    {
        "question": "Quels sont les articles associés à la gamme {gamme} ?",
        "sql": "SELECT DISTINCT ARTI, DESI FROM Bippage WHERE GAMM = '{gamme}'",
        "params": ["gamme"]
    },
    {
        "question": "Quels sont les ordres confirmés entre {date1} et {date2} ?",
        "sql": "SELECT * FROM Bippage WHERE DT_CONFIRMEE BETWEEN '{date1}' AND '{date2}'",
        "params": ["date1", "date2"]
    },
    {
        "question": "Quelles sont les opérations avec un nombre de jours supérieur à {nbj} ?",
        "sql": "SELECT * FROM Bippage WHERE NBJ_T0 > {nbj}",
        "params": ["nbj"]
    },
    {
        "question": "Liste les références produit avec leur quantité totale.",
        "sql": "SELECT GROF, SUM(QTE) AS total_qte FROM Bippage GROUP BY GROF"
    },
    {
        "question": "Quels postes ont été opérés par {operateur} ?",
        "sql": "SELECT DISTINCT POST FROM Bippage WHERE QUI = '{operateur}'",
        "params": ["operateur"]
    },
    {
        "question": "Quels sont les produits dont la longueur dépasse {n_longueur} ?",
        "sql": "SELECT * FROM Bippage WHERE LONGUEUR > '{n_longueur}'",
        "params": ["n_longueur"]
    },
    {
        "question": "Quels dossiers ont été confirmés après {date} ?",
        "sql": "SELECT DISTINCT DOSSIER FROM Bippage WHERE DT_CONFIRMEE > '{date}'",
        "params": ["date"]
    },
    {
        "question": "Quels articles ont été scannés sans date de commande ?",
        "sql": "SELECT ARTI, SCAN_CDE FROM Bippage WHERE DT_CDE IS NULL"
    },
    {
        "question": "Liste des clients ayant utilisé la grille {n_grille}.",
        "sql": "SELECT DISTINCT CLNT_NOM FROM Bippage WHERE GRILLE = '{n_grille}'",
        "params": ["n_grille"]
    },

    # Liste des anomalies
    {
        "question": "Quels sont les types d'anomalies enregistrées ?",
        "sql": "SELECT DISTINCT type FROM anomalies"
    },
    {
        "question": "types d'anomalies",
        "sql": "SELECT DISTINCT type FROM anomalies"
    },
    {
        "question": "Quels sont les opérateurs ayant enregistré des anomalies ?",
        "sql": "SELECT DISTINCT operateur FROM anomalies WHERE operateur IS NOT NULL AND type != 'Aucune anomalie'"
    },
    {
        "question": "Combien d'anomalies ont été enregistrées au total ?",
        "sql": "SELECT COUNT(*) AS total_anomalies FROM anomalies Where type != 'Aucune anomalie'"
    },
    {
        "question": "somme des anomalies",
        "sql": "SELECT COUNT(*) AS total_anomalies FROM anomalies Where type != 'Aucune anomalie'"
    },
    {
        "question": "Quels GROF ont des anomalies de type {type} ?",
        "sql": "SELECT DISTINCT grof FROM anomalies WHERE type = '{type}'",
        "params": ["type"]
    },
    {
        "question": "Quels GROF ont des phases non réalisées ?",
        "sql": "SELECT DISTINCT grof FROM anomalies WHERE type = 'Phase non réalisée'"
    },
    {
        "question": "Combien d'anomalies ont été enregistrées par opérateur ?",
        "sql": "SELECT operateur, COUNT(*) AS nb_anomalies FROM anomalies WHERE type != 'Aucune anomalies' AND operateur IS NOT NULL GROUP BY operateur"
    },
    {
        "question": "Quelles sont les phases concernées par des retards ?",
        "sql": "SELECT DISTINCT phase FROM anomalies WHERE type = 'Retard'"
    },
    {
        "question": "Quels sont les détails des anomalies pour le GROF {GROF} ?",
        "sql": "SELECT type, phase, operateur, details FROM anomalies WHERE grof = '{GROF}'"
    },
    {
        "question": "Quel est le nombre total d'anomalies par type ?",
        "sql": "SELECT type, COUNT(*) AS total FROM anomalies GROUP BY type"
    },
    {
        "question": "Liste des GROF ayant plus de {n} anomalies ?",
        "sql": "SELECT grof, COUNT(*) AS total FROM anomalies GROUP BY grof HAVING COUNT(*) > {n}",
        "params" :["n"]
    },
    {
        "question": "Quelles sont les dates où des anomalies ont été détectées ?",
        "sql": "SELECT DISTINCT Date FROM anomalies ORDER BY Date"
    },
    {
        "question": "Quels opérateurs ont travaillé sur des phases en retard supérieures à {nj} jours ?",
        "sql": "SELECT DISTINCT operateur FROM anomalies WHERE type = 'Retard' AND DT_Jalon > {nj}",
        "params":["nj"]
    },
    {
        "question": "Quelles sont les phases non réalisées sans opérateur assigné ?",
        "sql": "SELECT grof, phase FROM anomalies WHERE type = 'Phase non réalisée' AND operateur IS NULL"
    },
    {
        "question":"combien d'anomalies par operateur {op}",
        "sql":"select {op},sum(Ano) FROM anomalies",
        "params":["op"]
    },
    # Liste des rendement
    {
        "question": "Quels sont les opérateurs ayant enregistré une note supérieure à 0 ?",
        "sql": "SELECT DISTINCT QUI FROM rendement WHERE Note > 0"
    },
    {
        "question": "Quelle est la quantité totale enregistrée par l'opérateur {operateur} ?",
        "sql": "SELECT SUM(QTE_TOTALE) AS quantite_totale FROM rendement WHERE QUI = '{operateur}'",
        "params": ["operateur"]
    },
    {
        "question": "Quels sont les DORDRE traités pour la catégorie {categorie} ?",
        "sql": "SELECT DISTINCT DORDRE FROM rendement WHERE CATEGORIE = '{categorie}'",
        "params": ["categorie"]
    },
    {
        "question": "Quelle est la moyenne des pourcentages atteints pour chaque opérateur ?",
        "sql": "SELECT QUI, AVG(POURCENTAGE) AS moyenne_pourcentage FROM rendement GROUP BY QUI"
    },
    {
        "question": "Quels jours l'opérateur {operateur} a-t-il travaillé ?",
        "sql": "SELECT DISTINCT DATE FROM rendement WHERE QUI = '{operateur}'",
        "params": ["operateur"]
    },
    {
        "question": "Quel est le total de QTE_TOTALE par DORDRE ?",
        "sql": "SELECT DORDRE, SUM(QTE_TOTALE) AS total_qte FROM rendement GROUP BY DORDRE"
    },
    {
        "question": "Quels enregistrements ont un pourcentage supérieur à {seuil} ?",
        "sql": "SELECT * FROM rendement WHERE POURCENTAGE > {seuil}",
        "params": ["seuil"]
    },
    {
        "question": "Quels sont les opérateurs ayant atteint plus de {pourcent} % ?",
        "sql": "SELECT DISTINCT QUI FROM rendement WHERE POURCENTAGE > {pourcent}",
        "params": ["pourcent"]
    },
    {
        "question": "Combien de jours l'opérateur {operateur} a-t-il obtenu une note non nulle ?",
        "sql": "SELECT COUNT(DISTINCT DATE) AS nb_jours FROM rendement WHERE QUI = '{operateur}' AND Note > 0",
        "params": ["operateur"]
    },
    {
        "question": "Quelle est la note maximale enregistrée par chaque opérateur ?",
        "sql": "SELECT QUI, MAX(Note) AS note_max FROM rendement GROUP BY QUI"
    }
]