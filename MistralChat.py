import streamlit as st
import os
import faiss
import pickle
from mistralai.client import Mistral
from dotenv import load_dotenv
from utils.query_classifier import classify_query_intent
import numpy as np

#Configuration de la connexion à Mistral api
load_dotenv()
api_key = os.getenv("MISTRAL_API_KEY")
client = Mistral(api_key=api_key)
model = "mistral-large-latest"

#Chargement de la mémoire
#Charger l'index et les textes une seule fois
@st.cache_resource #Eviter de recharger les fichiers à chaque clic
def load_rag_assets():
    index = faiss.read_index("mairie_index.faiss")
    with open("chunks.pkl", "rb") as f:
        chunks = pickle.load(f)
    return index, chunks

index, chunks = load_rag_assets()

def find_context(question, k=3):
    """
        Trouve les k segments les plus proche de la question
    """

    #Embedding de la question
    response = client.embeddings.create(model="mistral-embed", inputs=[question])
    question_vec = np.array([response.data[0].embedding]).astype("float32")

    #Recherche des k segments les plus proches
    distances, indices = index.search(question_vec, k)
    
    #Récupérer les textes correspondants
    extraits = [chunks[i] for i in indices[0]]
    return "\n\n".join(extraits)

#Initialisation de l'historique des conversations
if "messages" not in st.session_state: #vérifier si la clé existe dans le dictionnaire perssistant
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Bonjour je suis l'assistant virtuel de la mairie. Comment puis-je vous aider aujourd'hui ?" #Message d'accueil
        }
    ]

#Construction du prompt avec l'historique
def build_prompt_session(messages, max_messages=10):
    """
        Fonction permettant la gestion de l'historique de la conversation entre l'utilisateur de l'assitant
        afin de suivre le court de la conversation et garder le context.

        @params
        messages: listes des messages de l'échange entre l'user et l'assistant
        max_messages: nombre maximal de messages à garder comme historique pour pas dépasser les contraintes de tokens
    """

    #Récupérer les 10 derniers messages s'il y en a plus de 10, 10 par défaut
    recent_messages = messages[-max_messages:] if len(messages) > max_messages else messages

    formatted_messages = [{"role": msg["role"], "content": msg["content"]} for msg in recent_messages]

    return formatted_messages


#Génération de réponse via l'api
def generate_response(prompt_messages):
    try:
        response = client.chat.complete(model=model, messages=prompt_messages)
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"Erreur lors de la génération de la réponse: {e}")
        return "Je suis désolé, j'ai rencontré un problème, Veuillez réessayer."

#-----------------------------------------------------------------------------------------
#Contruction de l'interface utilisateur

st.title("Josiane, Assitant virtuel de la Mairie")

#Affichage des messages précédents
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.write(message["content"])

#Traitement des entrées utilisateurs et génération de réponses
if prompt := st.chat_input("Comment puis-je vous aider ?"):
    #Ajout du message de l'utilisateur à l'historique
    st.session_state.messages.append({"role": "user", "content": prompt})

    #Affichage du message de l'utilisateur
    with st.chat_message("user"):
        st.write(prompt)

    #Enregistrer le prompt dans l'historique
    prompt_messages = build_prompt_session(st.session_state.messages, 11)

    #Donner une indentité
    prompt_messages.append({
        "role": "system",
        "content": "Tu t'appelles Josiane, tu es un l'assistant virtuel de la mairie de Trifoullis sur Loire" #Message d'accueil
    })

    #Voir si on besoin d'utiliser notre index
    intent = classify_query_intent(prompt, client=client, model=model)
    if intent == "rag":
        #Chercher les infos dans nos docs vectorisés
        context = find_context(prompt)
        
        #On crée un message système invisible pour l'utilisateur mais lu par l'IA
        system_instruction = {
            "role": "system",
            "content": f"Utilise ces infos pour répondre : {context}. Si l'info n'y est pas, dis-le poliment."
        }
        #Préparation du prompt avec l'historique
        prompt_messages = [system_instruction] + prompt_messages 

    #Affichage d'un indicateur de chargement
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        message_placeholder.text("En train de réféchir...")

        #Génération de la réponse
        response = generate_response(prompt_messages)

        #Affichage de la réponse
        message_placeholder.write(response)

        #Ajout de la réponse à l'historique
        st.session_state.messages.append({"role": "assistant", "content": response})
