import streamlit as st
import os
from mistralai.client import MistralClient
from dotenv import load_dotenv

#Configuration de la connexion à Mistral api
load_dotenv()
api_key = os.getenv("MISTRAL_API_KEY")
client = MistralClient(api_key=api_key)
model = "mistral-large-latest"

#Initialisation de l'historique des conversations
if "messages" not in st.session_state: #vérifier si la clé existe dans le dictionnaire perssistant
    st.session_state.messages = [{
        "role": "assistant",
        "content": "Bonjour je suis l'assistant virtuel de la marie. Comment puis-je vous aider aujourd'hui ?" #Message d'accueil
    }]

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

    formatted_messages = [{"role": msg["role"], "content": msg["content"]} for msg in messages]

    return formatted_messages