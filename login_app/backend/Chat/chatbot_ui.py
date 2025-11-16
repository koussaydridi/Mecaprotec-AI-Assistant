from fastapi import FastAPI
import requests
import mysql.connector
from vector_store import load_or_create_faiss_index
from datetime import datetime
from faqs import faq
import numpy as np
import json
import os
from power_url import get_report

app = FastAPI()

# Connexion MySQL
CONFIG = {
    "host": "localhost",
    "database": "pfedata",
    "user": "root",
    "password": "koussay123@**",
}


# Charger l'index et le modèle
index, embed_model = load_or_create_faiss_index()


# Génère une réponse depuis Mistral via Ollama
def generate_response(prompt: str) -> str:
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "mistral:instruct",
                "temperature": 0.7,
                "prompt": prompt,
                "max_new_tokens": 100,
                "top_p": 0.95,
                "top_k": 50,
                "repetition_penalty": 1.2,
                "stop": ["\n\n"],
                "seed": None,
                "n": 1,
                "return_past": True,
                "stream": False
            }
        )
        data = response.json()
        return data.get("response", "").strip()
    except Exception as e:
        return f"Erreur avec Mistral : {e}"
    
def get_closest_sql(user_input):
    user_embedding = embed_model.encode([user_input])[0]
    D, I = index.search(np.array([user_embedding]), k=1)
    distance = D[0][0]
    best_match_index = I[0][0]

    if distance < 0.5:   
        return faq[best_match_index]["sql"]
    else:
        return None   


# Génère une requête SQL basée sur la table Bippage
def generate_sql_from_question(user_input: str) -> str:
    prompt = f"""
        Tu es un expert SQL. Convertis la question utilisateur en requête SQL basée sur les deux tables :

        1. Table 'Bippage' avec ces colonnes :
        GROF, ORFA, ARTI, DESI, QTE, DORDRE, GAMM, CLNT_CODE, CLNT_NOM, PHASE, POST, RKP, GF, DOC_GF, NORM, DOC_NORM, AFFA, SCAN_CDE, DT_CDE, OU, GRILLE, MACH, MACH_LIB, QUI, QUAND, DT_BIPPAGE, ORDRE, NBJ_T0, DOSSIER, DT_CONFIRMEE, LONGUEUR, PRIORITE

        2. Table 'anomalies' avec ces colonnes :
        grof,type,phase,operateur,details,Date,DT_Jalon,Ano

        3. Table 'Rendement' avec ces colonnes :
        QUI,DATE,DORDRE,CATEGORIE,OBJECTIF,QTE_TOTALE,Note

        Utilise **exactement** les noms de colonnes ci-dessus, sans les modifier. Tu peux faire des jointures si nécessaire.

        Question : {user_input}

        Si tu as besoin de faire une jointure entre les tables, utilise les noms exacts des colonnes. Donne uniquement la requête SQL sans explication.
        Si la question n'est pas claire, réponds par "Donne un question claire".
        """
    return generate_response(prompt)


# Formatage des dates
def format_date(val):
    if isinstance(val, datetime):
        return val.strftime("%d/%m/%Y à %H:%M")
    elif isinstance(val, str) and "-" in val:
        try:
            dt = datetime.fromisoformat(val)
            return dt.strftime("%d/%m/%Y")
        except:
            return val
    return val

# Formatage des durées
def format_duration(val):
    try:
        days = int(val)
        if days < 1:
            return f"{round(days*24)} heures"
        elif days == 1:
            return "1 jour"
        return f"{days} jours"
    except:
        return val

# Description des colonnes pour des phrases naturelles
column_descriptions_Bippage = {
    "QTE": "quantité",
    "QUI": "personne impliquée",
    "CLNT_NOM": "nom du client",
    "DT_BIPPAGE": "date de bippage",
    "NBJ_T0": "nombre de jours",
    "PRIORITE": "niveau de priorité",
    "ORDRE": "ordre de production",
    "PHASE": "phase du projet",
    "MACH": "machine",
    "GAMM": "gamme",
    "DT_CONFIRMEE": "date confirmée",
    "LONGUEUR": "longueur",
    "DOSSIER": "dossier",
    "DT_CDE": "date de commande",
    "OU": "emplacement",
    "SCANN_CDE": "code de commande scanné",
    "GROF": "groupe de fabrication",
    "ORFA": "ordre de fabrication",
    "ARTI": "article",
    "DESI": "désignation",
    "DORDRE": "date d'ordre",
    "POST": "poste de travail",
    "RKP": "référence de pièce"

}
column_descriptions_Anomalie={
    "grof": "groupe de fabrication",
    "type": "type d'anomalie",
    "phase": "phase du projet",
    "operateur": "opérateur",
    "details": "détails de l'anomalie",
    "Date": "date de l'anomalie",
    "DT_Jalon": "Nombre de jour jalon",
    "Ano": "Nombre d'anomalie"

}

def describe_column(col):
    return column_descriptions_Bippage.get(col.upper()) or column_descriptions_Anomalie.get(col.upper()) or col.lower().replace("_", " ")

def get_sql_from_question(question_text, **kwargs):
    # Iterate through the faq entries
    for entry in faq:
        # Check if the user's question is in the faq entry
        if question_text.lower() in entry["question"].lower():
            # If there are parameters to format, use them
            if "params" in entry:
                return entry["sql"].format(**kwargs)
            else:
                return entry["sql"]
    return None



def save_interaction_to_json(question: str, answer: str, file_path="interactions.json"):
    interaction = {
        "question": question,
        "response": answer
    }

    # Vérifier si le fichier existe
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = []

    # Ajouter la nouvelle interaction
    data.append(interaction)

    # Sauvegarder dans le fichier
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


# Exécute une requête SQL sur la table Bippage
def execute_sql_query(query: str, chunk_size=100) -> str:
    try:
        conn = mysql.connector.connect(**CONFIG)
        cursor = conn.cursor()
        cursor.execute(query)

        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "ℹ️ Aucun résultat trouvé."

                
        
        if len(columns) == 1 and columns[0].upper() == "QTE":
            total_quantity = sum([row[0] for row in rows])
            return f"📊 Résultats : La somme des quantités est {total_quantity}"


        # Si une seule colonne + une seule ligne → réponse directe
        if len(columns) == 1 and len(rows) == 1:
            col = columns[0].upper()
            val = rows[0][0]

            if "DATE" in col or "DT_" in col:
                val = format_date(val)
            elif "NBJ" in col or "DUREE" in col:
                val = format_duration(val)

            return f"🗂️ {describe_column(col).capitalize()} : {val}"

        # Si colonne 'QUI' → liste des personnes distinctes
        if columns == ['QUI']:
            personnes = sorted({row[0] for row in rows})
            return "👷 Personnes impliquées :\n- " + "\n- ".join(personnes) + f"\n*(total : {len(personnes)})*"

        # Sinon, tableau intelligent
        result_text = "📊 Résultats :\n"
        result_text += " | ".join([describe_column(c).capitalize() for c in columns]) + "\n"
        for row in rows:
            formatted_row = []
            for val, col in zip(row, columns):
                if "DATE" in col or "DT_" in col:
                    formatted_row.append(format_date(val))
                elif "NBJ" in col or "DUREE" in col:
                    formatted_row.append(format_duration(val))
                else:
                    formatted_row.append(str(val))
            result_text += " | ".join(formatted_row) + "\n"

        return result_text.strip()

    except Exception as e:
        return f"❌ Erreur SQL : {e}"

# Traitement principal
def process_user_input(user_input: str) -> str:
    try:
        # Essayer d'abord avec base vectorielle
        matched_sql = get_sql_from_question(user_input)
        if matched_sql:
            return execute_sql_query(matched_sql)

        # Sinon, générer via LLM
        sql_query = generate_sql_from_question(user_input)
        if "SELECT" in sql_query.upper():
            return execute_sql_query(sql_query)
        else:
            return f"(Réponse du modèle)\n{sql_query}"
    except Exception as e:
        return f"❌ Erreur de traitement : {e}"

"""
# Endpoint API
@app.get("/chat/{user_input}")
def chat(user_input: str):
    try:
        response = process_user_input(user_input)

        save_interaction_to_json(user_input, response)
        report_response = get_report(user_input)
        if "message" in report_response:
            report_link = report_response["message"]
            response += f"\n\n🔗 Lien Power BI : {report_link}"
        else:
            response += "\n\n🔗 Aucun lien Power BI trouvé."

        return {"response": response}
    except Exception as e:
        print(f"ERREUR CRITIQUE: {str(e)}")
        return {"response": "Erreur interne du serveur"}

@app.get("/")
def read_root():
    return {"message": "Bienvenue dans le chatbot SQL (table Bippage) avec Mistral via Ollama  vec!"}
 

"""