from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import auth,chat_routes

app = FastAPI(
    title="API Authentification Flutter",
    description="Backend FastAPI pour gérer l'inscription et la connexion avec une base de données MySQL",
    version="1.0.0",
)
origins = ["*"]  # pour autoriser tout le monde temporairement


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # Liste des origines autorisées
    allow_credentials=True,
    allow_methods=["*"],  # Autorise toutes les méthodes HTTP
    allow_headers=["*"],  # Autorise tous les en-têtes HTTP
)


# Inclusion des routes d'authentification
app.include_router(auth.router, prefix="/auth", tags=["Authentification"])
app.include_router(chat_routes.router,prefix="/chat", tags=["Chat"]) 
@app.get("/")
def root():
    return {"message": "Bienvenue sur l'API d'authentification"}
