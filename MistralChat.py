import streamlit as st
import os
from mistralai.client import Mistral
from dotenv import load_dotenv

#Configuration de la connexion à Mistral api
load_dotenv()
api_key = os.getenv("MISTRAL_API_KEY")
client = Mistral(api_key=api_key)
model = "mistral-large-latest"

#Initialisation de l'historique des conversations
if "messages" not in st.session_state: #vérifier si la clé existe dans le dictionnaire perssistant
    st.session_state.messages = [
        {
            "role": "system",
            "content": "Tu t'appelles Josiane, tu es un l'assistant virtuel de la mairie de Trifoullis sur Loire" #Message d'accueil
        },
        {
            "role": "assistant",
            "content": "Bonjour je suis l'assistant virtuel de la marie. Comment puis-je vous aider aujourd'hui ?" #Message d'accueil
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

    #Préparation du prompt avec l'historique
    prompt_messages = build_prompt_session(st.session_state.messages)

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
