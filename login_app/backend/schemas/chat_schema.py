from pydantic import BaseModel
from datetime import datetime

class ChatCreate(BaseModel):
    username: str
    question_utilisateur: str
    réponse_chat: str
    temps_réponse: datetime  # Utilisation de datetime pour une meilleure gestion
    temps_envoyer: datetime = None  # Optionnel : Peut être fourni lors de l'ajout du chat

    class Config:
        # Cette configuration permet de valider les dates au format ISO
        json_encoders = {
            datetime: lambda v: v.isoformat()  # Format ISO pour datetime
        }
