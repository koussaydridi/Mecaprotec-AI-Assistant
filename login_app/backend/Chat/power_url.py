from fastapi import FastAPI
import re

app = FastAPI()

reports_db = {
    "bippage": {
        "report_id": "0dad48e9-5376-4b62-98c4-5f5d1644073f",
        "group_id": "me",
        "page_id": "995314410a715a1ea64a"
    },
    "anomalie": {
        "report_id": "0dad48e9-5376-4b62-98c4-5f5d1644073f",
        "group_id": "me",
        "page_id": "6318922f45d54b409471"
    },
    "rendement_operateurs": {
        "report_id": "0dad48e9-5376-4b62-98c4-5f5d1644073f",
        "group_id": "me",
        "page_id": "2c42d94f1ed9a090471b"
    },
    "rendement_detailler": {
        "report_id": "0dad48e9-5376-4b62-98c4-5f5d1644073f",
        "group_id": "me",
        "page_id": "e61286217314518a0670"
    },
    "classification": {
        "report_id": "0dad48e9-5376-4b62-98c4-5f5d1644073f",
        "group_id": "me",
        "page_id": "e7fff92a1181001914e6"
    },
}

def normalize_name(name: str) -> str:
    # Remplace espaces et accents pour correspondre aux clés du dict
    return (
        name.lower()
            .replace("é", "e")
            .replace("è", "e")
            .replace("à", "a")
            .replace(" ", "_")
            .rstrip("s")
    )

def extract_report_name(user_input: str) -> str | None:
    # Liste de mots-clés possibles (accentués ou non)
    keywords = [
        "bippage", "anomalie",
        "rendement opérateurs", "rendement operateurs",
        "rendement détailler", "rendement detailler",
        "classification"
    ]
    pattern = r"\b(" + "|".join(re.escape(k) for k in keywords) + r")\b"
    match = re.search(pattern, user_input, re.IGNORECASE)
    if match:
        return normalize_name(match.group(0))
    return None

@app.get("/powerbi")
def get_report(user_input: str):
    report_name = extract_report_name(user_input)
    if report_name:
        link = link_power_bi(report_name)
        if link:
            return {
                "message": f"Voici votre rapport Power BI pour '{report_name}' : {link}"
            }
        else:
            return {"message": f"Aucun rapport Power BI trouvé pour '{report_name}'."}
    return {"message": "Aucun rapport demandé."}

def link_power_bi(report_name: str):
    report = reports_db.get(report_name)
    if not report:
        return None
    report_id = report["report_id"]
    group_id = report["group_id"]
    page_id = report.get("page_id", "")
    link = f"https://app.powerbi.com/groups/{group_id}/reports/{report_id}"
    if page_id:
        link += f"/{page_id}"
    link += "?experience=power-bi"
    return link


"""
def analyze_question(question):
    # Rechercher un mot-clé pour le rapport (ex: 'ventes', 'produits', etc.)
    report_name = None
    if 'ventes' in question.lower():
        report_name = 'ventes'
    elif 'produits' in question.lower():
        report_name = 'produits'
    
    return report_name
"""