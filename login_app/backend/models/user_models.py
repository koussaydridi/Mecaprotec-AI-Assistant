from datetime import datetime
from database.data import get_db_connection

class Utilisateur:
    @staticmethod
    def create_table():
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS utilisateur (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nom VARCHAR(255),
                first_name VARCHAR(255),
                email VARCHAR(255) UNIQUE,
                password VARCHAR(255),
                phone VARCHAR(15)
            )
        """)
        connection.commit()
        connection.close()

class Register:
    @staticmethod
    def add_user(nom, first_name, email, password, phone):
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT id FROM utilisateur WHERE email=%s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            print(f"❌ Utilisateur avec l'email {email} existe déjà.")
            connection.close()
            return

        cursor.execute("""
            INSERT INTO utilisateur (nom, first_name, email, password, phone)
            VALUES (%s, %s, %s, %s, %s)
        """, (nom, first_name, email, password, phone))
        connection.commit()
        connection.close()
        print(f"✅ Utilisateur '{nom} {first_name}' enregistré avec succès.")

class Login:
    @staticmethod
    def create_table():
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS login (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                date_entrée DATETIME,
                date_sortie DATETIME,
                temps INT,
                password VARCHAR(255),
                FOREIGN KEY (user_id) REFERENCES utilisateur(id)
            )
        """)
        connection.commit()
        connection.close()

    @staticmethod
    def add_user(nom, password):
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT id FROM utilisateur WHERE nom=%s AND password=%s", (nom, password))
        user = cursor.fetchone()

        if not user:
            print(f"❌ Utilisateur '{nom}' non trouvé ou mot de passe incorrect.")
            connection.close()
            return

        user_id = user[0]

        cursor.execute("SELECT * FROM login WHERE user_id=%s AND date_sortie IS NULL", (user_id,))
        existing_session = cursor.fetchone()

        if existing_session:
            print(f"⚠️ Utilisateur '{nom}' a déjà une session ouverte.")
        else:
            date_entrée = datetime.now()
            cursor.execute("""
                INSERT INTO login (user_id, date_entrée, password)
                VALUES (%s, %s, %s)
            """, (user_id, date_entrée, password))
            connection.commit()
            print(f"✅ Session créée pour '{nom}' à {date_entrée}.")
        
        connection.close()

    @staticmethod
    def update_time(nom):
        date_sortie = datetime.now()
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT id FROM utilisateur WHERE nom = %s", (nom,))
        user = cursor.fetchone()

        if not user:
            print(f"❌ Utilisateur '{nom}' non trouvé.")
            return

        user_id = user[0]

        cursor.execute("""
            SELECT id, date_entrée FROM login
            WHERE user_id = %s AND date_sortie IS NULL
            ORDER BY date_entrée DESC
            LIMIT 1
        """, (user_id,))
        session = cursor.fetchone()

        if session:
            id_session, date_entrée = session
            cursor.execute("""
                UPDATE login
                SET date_sortie = %s,
                    temps = TIMESTAMPDIFF(SECOND, date_entrée, %s)
                WHERE id = %s
            """, (date_sortie, date_sortie, id_session))
            connection.commit()
            print(f"✅ Session fermée pour '{nom}' à {date_sortie}. Temps passé: {date_sortie - date_entrée}.")
        else:
            print(f"⚠️ Aucune session ouverte trouvée pour '{nom}'.")

        connection.close()

class Discussion:
    @staticmethod
    def create_table():
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS discussion (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES utilisateur(id)
            )
        """)
        connection.commit()
        connection.close()

    @staticmethod
    def add_discussion(user_id=None):  # user_id est optionnel
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO discussion (user_id)
                VALUES (%s)
            """, (user_id,))
            discussion_id = cursor.lastrowid
            connection.commit()
            print(f"✅ Discussion ajoutée (ID: {discussion_id})")
            return discussion_id
        except Exception as e:
            print(f"❌ Erreur SQL : {e}")
            return None
        finally:
            connection.close()


class Chat:
    @staticmethod
    def create_table():
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                discussion_id INT,
                question_utilisateur TEXT,
                réponse_chat TEXT,
                temps_réponse DATETIME,
                temps_envoyer DATETIME,
                FOREIGN KEY (user_id) REFERENCES utilisateur(id),
                FOREIGN KEY (discussion_id) REFERENCES discussion(id)
            )
        """)
        connection.commit()
        connection.close()

class ChatManager:
    @staticmethod
    def add_chat(user_id, discussion_id, question_utilisateur, réponse_chat, temps_réponse, temps_envoyer):
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO chat (user_id, discussion_id, question_utilisateur, réponse_chat, temps_réponse, temps_envoyer)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, discussion_id, question_utilisateur, réponse_chat, temps_réponse, temps_envoyer))
        connection.commit()
        connection.close()
        print(f"✅ Chat ajouté pour la discussion {discussion_id}.")

def main():
    Utilisateur.create_table()
    Login.create_table()
    Discussion.create_table()
    Chat.create_table()

if __name__ == "__main__":
    main()
