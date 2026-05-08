import numpy as np
import faiss
import pickle

"""
Ici, on s'occupe de la sémantique. C'est là que l'on transforme le texte en vecteurs pour que l'IA puisse "comparer" les sens des phrases.
"""

def get_embeddings(texts, client, model="mistral-embed"):
    """
        Transforme une liste de textes en vecteurs via l'API de Mistral.
    """
    #client = Mistral(api_key=os.getenv("MISTRAL_API_KEY"))
    response = client.embeddings.create(model=model, inputs=texts)

    #FAISS a besoin de tableaux NumPy en format float32 pour être ultra rapide
    return np.array([d.embedding for d in response.data]).astype("float32")


def create_and_save_local_index(texts, embeddings, index_path="mairie_index.faiss", chunks_path="chunks.pkl"):
    """
        Stocke les vecteurs dans FAISS et les textes dans un fichier Pickle.
    """
    dimension = embeddings.shape[1] #La taille du vecteur (1024 pour mistral)

    #IndexFlatL2 est l'index le plus précis: il calcule la distance euclidienne entree la question et tous les documents
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    #On sauvegarde l'index(les chiffres)
    faiss.write_index(index, index_path)


    #Faiss ne sauvegardant pas la lsiste de text originale on la stocke donc pour pouvoir afficher la réponse à josiane
    with open(chunks_path, "wb") as f:
        pickle.dump(texts, f)