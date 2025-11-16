import hashlib
import os

# Hacher le mot de passe avec un sel
def hash_password(password: str) -> str:
    # Générer un sel unique
    salt = os.urandom(16)  # génère un sel de 16 octets
    # Créer un objet hashlib avec l'algorithme SHA-256
    password_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    # Retourner le sel et le hachage sous forme hexadécimale
    return salt.hex() + ":" + password_hash.hex()

# Vérifier le mot de passe
def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Séparer le sel du hachage stocké
    salt_hex, stored_hash_hex = hashed_password.split(":")
    salt = bytes.fromhex(salt_hex)
    stored_hash = bytes.fromhex(stored_hash_hex)
    
    # Créer un nouveau hachage avec le mot de passe fourni et le même sel
    new_hash = hashlib.pbkdf2_hmac('sha256', plain_password.encode('utf-8'), salt, 100000)
    
    # Vérifier si les hachages correspondent
    return stored_hash == new_hash
