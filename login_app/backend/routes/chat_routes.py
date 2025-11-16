from fastapi import APIRouter, HTTPException
from database.data import get_db_connection
from datetime import datetime
import requests
import mysql.connector
from Chat.vector_store import load_or_create_faiss_index
from datetime import datetime
from Chat.faqs import faq
import numpy as np
import json
import os
from fastapi.responses import JSONResponse
from Chat.power_url import get_report ,extract_report_name
from models.user_models import Discussion,ChatManager
router = APIRouter()


# Connexion MySQL
CONFIG = {
    "host": "localhost",
    "database": "finalpfe",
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
                "seed": None,
                "n": 1,
                "return_past": True,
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

def generate_sql_from_question(user_input: str) -> str:
    greetings = ["bonjour", "salut", "hello", "hey", "yo", "coucou", "ça va", "cv", "hi"]

    if any(greet in user_input.lower() for greet in greetings):
        return "Bonjour ! Comment puis-je vous aider aujourd'hui ?"

    response = ""  # Initialisation de la variable response
    
    report_name = extract_report_name(user_input)
    if report_name:
        report_response = get_report(user_input)
        if report_response.get("message") and "Report not found" not in report_response["message"]:
            response += f"{report_response['message']}"
        else:
            response += "Désolé, aucun rapport Power BI correspondant n'a été trouvé."
        return response

    prompt = f"""
Tu es un assistant expert en SQL. Ta tâche est de convertir une question utilisateur en **requête SQL valide**, basée uniquement sur les deux tables suivantes :

1. Table `Bippage` avec ces colonnes :
GROF, ORFA, ARTI, DESI, QTE, DORDRE, GAMM, CLNT_CODE, CLNT_NOM, PHASE, POST, RKP, GF, DOC_GF, NORM, DOC_NORM, AFFA, SCAN_CDE, DT_CDE, OU, GRILLE, MACH, MACH_LIB, QUI, QUAND, DT_BIPPAGE, ORDRE, NBJ_T0, DOSSIER, DT_CONFIRMEE, LONGUEUR, PRIORITE

2. Table `anomalies` avec ces colonnes :
grof, type, phase, operateur, details, Date, DT_Jalon, Ano

3. Table `rendement` avec ces colonnes :
QUI, DATE, DORDRE, CATEGORIE, QTE_TOTALE, OBJECTIF, POURCENTAGE, Note

Règles importantes :
- Utilise **uniquement** les noms de colonnes fournis, sans les renommer ou les reformuler.
- Si une jointure est nécessaire, utilise une colonne commune comme `grof` ou `phase`.
- Si la question n’est pas claire, retourne exactement : `Donne une question claire.`

Question utilisateur : {user_input}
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
    "DORDRE": "Nom Client",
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
column_descriptions_Rendement = {
    "QUI": "opérateur",
    "DATE": "date de production",
    "DORDRE": "Nom Client",
    "CATEGORIE": "Catégorie des pièces",
    "QTE_TOTALE": "Quantité produite",
    "OBJECTIF": "Objectif de production",
    "POURCENTAGE": "Taux de réalisation = (Quantité produite / Objectif de production)",
    "Note": "Évaluation qualitative"
}




def describe_column(col):
    return column_descriptions_Bippage.get(col.upper()) or column_descriptions_Anomalie.get(col.upper()) or column_descriptions_Rendement.get(col.upper()) or col.lower().replace("_", " ")

def get_sql_from_question(question_text, **kwargs):
    for entry in faq:
        if question_text.lower() in entry["question"].lower():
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
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = []
    data.append(interaction)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def execute_sql_query(query: str, chunk_size=100) -> str:
    try:
        conn = mysql.connector.connect(**CONFIG)
        cursor = conn.cursor()
        cursor.execute(query)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "Aucun résultat trouvé."

        if len(columns) == 1 and columns[0].upper() == "QTE":
            total_quantity = sum([row[0] for row in rows])
            return f"Résultats : La somme des quantités est {total_quantity}"

        if len(columns) == 1 and len(rows) == 1:
            col = columns[0].upper()
            val = rows[0][0]

            if "DATE" in col or "DT_" in col:
                val = format_date(val)
            elif "NBJ" in col or "DUREE" in col:
                val = format_duration(val)

            return f"{describe_column(col).capitalize()} : {val}"

        if columns == ['QUI']:
            personnes = sorted({row[0] for row in rows})
            return "Personnes impliquées :\n- " + "\n- ".join(personnes) + f"\n*(total : {len(personnes)})*"

        result_text = "Résultats :\n"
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
        return f"Erreur SQL : {e}"

def process_user_input(user_input: str) -> str:
    try:
        matched_sql = get_sql_from_question(user_input)
        if matched_sql:
            return execute_sql_query(matched_sql)

        sql_query = generate_sql_from_question(user_input)
        if "SELECT" in sql_query.upper():
            return execute_sql_query(sql_query)
        else:
            return f"Reponse : \n{sql_query}"
    except Exception as e:
        return f"Erreur de traitement : {e}"
    

@router.get("/{user_id}")
def get_chat_by_user(user_id: int, skip: int = 0, limit: int = 10):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Compte le nombre total de discussions
        cursor.execute("""
            SELECT COUNT(*) as total 
            FROM discussion 
            WHERE user_id = %s
        """, (user_id,))
        total = cursor.fetchone()['total']

        # Récupère les discussions paginées
        cursor.execute("""
            SELECT 
                d.id as discussion_id,
                d.date_creation,
                c.question_utilisateur,
                c.réponse_chat,
                c.temps_envoyer
            FROM discussion d
            LEFT JOIN chat c ON d.id = c.discussion_id
            WHERE d.user_id = %s
            ORDER BY d.date_creation DESC, c.temps_envoyer ASC
            LIMIT %s OFFSET %s
        """, (user_id, limit, skip))
        
        discussions = {}
        for row in cursor.fetchall():
            discussion_id = row['discussion_id']
            if discussion_id not in discussions:
                discussions[discussion_id] = {
                    'id': discussion_id,
                    'date_creation': row['date_creation'],
                    'messages': []
                }
            if row['question_utilisateur']:
                discussions[discussion_id]['messages'].append({
                    'question': row['question_utilisateur'],
                    'reponse': row['réponse_chat'],
                    'date': row['temps_envoyer']
                })
        
        return {
            "discussions": list(discussions.values()),
            "total": total,
            "skip": skip,
            "limit": limit
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


# ========================
# Endpoints FastAPI
# ========================
@router.post("/chat/{user_input}")
def chat(user_input: str, user_id: int = None):  
    # Créer une nouvelle discussion
    discussion_id = Discussion.add_discussion(user_id=user_id)  
    
    response = process_user_input(user_input)
    
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    temps_envoyer = datetime.now()
    
    ChatManager.add_chat(
        user_id=user_id,
        discussion_id=discussion_id,
        question_utilisateur=user_input,
        réponse_chat=response,
        temps_réponse=current_time,
        temps_envoyer=temps_envoyer
    )
    
    return JSONResponse(content={"response": response})

"""
def get_chat_response(user_input: str):
    response_data = chat(user_input)  
    response_text = response_data["response"]

    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S') 
    temps_envoyer = datetime.now()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO chat (username, question_utilisateur, réponse_chat ,temps_réponse,temps_envoyer) VALUES (%s, %s, %s, %s,%s)",
        ('anonymous', user_input, response_text, current_time,temps_envoyer )
    )
    conn.commit()
    cursor.close()
    conn.close()

    return response_data
"""