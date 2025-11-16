from fastapi import APIRouter, HTTPException
from database.data import get_db_connection
from schemas.user_schema import UserCreate, UserLogin,UserLogout, UserUpdate
from utils.hash import hash_password, verify_password
from datetime import datetime
router = APIRouter()

@router.post("/register")
def register(user: UserCreate):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Vérifier si le nom d'utilisateur existe
    cursor.execute("SELECT * FROM utilisateur WHERE nom = %s", (user.username,))
    existing_user = cursor.fetchone()

    if existing_user:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=400, detail="Nom d'utilisateur déjà existant")

    hashed_pwd = hash_password(user.password)

    # Ajouter un nouvel utilisateur
    cursor.execute("""
        INSERT INTO utilisateur (nom, password, email, first_name, phone,role)
        VALUES (%s, %s, %s, %s, %s,%s)
    """, (user.username, hashed_pwd, user.email, user.first_name, user.phone,user.role))
    
    conn.commit()
    cursor.close()
    conn.close()

    return {"message": "✅ Utilisateur enregistré avec succès"}

@router.post("/login")
def login(user: UserLogin):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Vérifier l'utilisateur
    cursor.execute("SELECT * FROM utilisateur WHERE nom = %s", (user.username,))
    db_user = cursor.fetchone()

    if not db_user or not verify_password(user.password, db_user["password"]):
        cursor.close()
        conn.close()
        raise HTTPException(status_code=401, detail="❌ Nom d'utilisateur ou mot de passe incorrect")

    # Vérifier s'il y a une session ouverte (pas de date_sortie)
    cursor.execute("""
        SELECT id FROM login
        WHERE user_id = %s AND date_sortie IS NULL
        ORDER BY date_entrée DESC
        LIMIT 1
    """, (user.username,))
    active_session = cursor.fetchone()

    if active_session:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=400, detail="⚠️ Vous êtes déjà connecté ! Veuillez vous déconnecter d'abord.")

    # Insérer la nouvelle session de connexion
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO login (user_id, password, date_entrée,username)
        VALUES (%s, %s, NOW(),%s)
    """, (db_user["id"], db_user["password"],db_user["nom"])) 


    conn.commit()
    cursor.close()
    conn.close()

    return {"message": f"✅ Bienvenue {user.username}" ,"user_id": db_user["id"],"role": db_user["role"]
}
@router.get("/users")
def get_all_users():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id, nom, email, role FROM utilisateur")
    users = cursor.fetchall()

    cursor.close()
    conn.close()

    return users
@router.put("/users/{user_id}")
def update_user(user_id: int, user: UserUpdate):  # Créez une classe UserUpdate
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE utilisateur
        SET nom = %s, email = %s, role = %s
        WHERE id = %s
    """, (user.nom, user.email, user.role, user_id))

    conn.commit()
    cursor.close()
    conn.close()

    return {"message": "✅ Utilisateur mis à jour avec succès"}


@router.get("/check_session/{username}")
def check_session(username: str):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM login 
        WHERE username = %s AND date_sortie IS NULL
        ORDER BY date_entrée DESC
        LIMIT 1
    """, (username,))
    active_session = cursor.fetchone()

    cursor.close()
    conn.close()

    if active_session:
        return {
            "status": "connected",
            "message": "✅ Session active",
            "user_id": active_session["user_id"]
        }
    else:
        return {
            "status": "disconnected",
            "message": "❌ Pas de session active"
        }


@router.post("/logout")
def logout(user: UserLogout):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Trouver la dernière session ouverte en utilisant username
    cursor.execute("""
        SELECT * FROM login 
        WHERE username = %s AND date_sortie IS NULL
        ORDER BY date_entrée DESC
        LIMIT 1
    """, (user.username,))
    active_session = cursor.fetchone()

    if not active_session:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=400, detail="⚠️ Vous n'êtes pas connecté.")

    # Calculer date_sortie et temps
    date_sortie = datetime.now()
    date_entrée = active_session["date_entrée"]
    temps_minutes = (date_sortie - date_entrée).total_seconds() / 60
    # Mettre à jour la session
    cursor.execute("""
        UPDATE login
        SET date_sortie = %s, temps = %s
        WHERE id = %s
    """, (date_sortie, temps_minutes, active_session["id"]))

    conn.commit()
    cursor.close()
    conn.close()

    return {"message": "✅ Déconnexion réussie",}
