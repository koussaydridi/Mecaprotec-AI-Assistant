
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from Chat.faqs import faq

# Chemins de sauvegarde
INDEX_PATH = "faiss_index.index"
EMBEDDINGS_PATH = "question_embeddings.npy"

# Chargement du modèle d'embedding
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

def load_or_create_faiss_index():
    if os.path.exists(INDEX_PATH) and os.path.exists(EMBEDDINGS_PATH):
        index = faiss.read_index(INDEX_PATH)
        embeddings = np.load(EMBEDDINGS_PATH)
    else:
        print("🔄 Génération des embeddings et de l'index FAISS...")
        questions = [item["question"] for item in faq]
        embeddings = embed_model.encode(questions)
        dimension = embeddings.shape[1]

        index = faiss.IndexFlatL2(dimension)
        index.add(np.array(embeddings))

        # Sauvegarde
        faiss.write_index(index, INDEX_PATH)
        np.save(EMBEDDINGS_PATH, embeddings)

    return index, embeddings

def add_faq_question(new_question, index, embeddings):
    # Encodage de la nouvelle question
    new_embedding = embed_model.encode([new_question])
    
    # Ajout au FAISS index
    index.add(np.array(new_embedding))

    # Mise à jour des embeddings
    updated_embeddings = np.vstack([embeddings, new_embedding])
    np.save(EMBEDDINGS_PATH, updated_embeddings)

    # Sauvegarde de l’index mis à jour
    faiss.write_index(index, INDEX_PATH)

    print(f"✅ Nouvelle question ajoutée à l'index : {new_question}")
    return updated_embeddings
