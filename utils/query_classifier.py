import streamlit as st

def classify_query_intent(prompt, client, model):
    """
        Fonction qui retourne rag si besoin il y a de faire appel au système RAG sinon retourne chat si le besoin ne se présente pas
    """
    try:
        query = {
            "role": "system",
            "content": (
                "Tu es un expert en classification d'intention. "
                "Réponds UNIQUEMENT avec le mot 'rag' ou le mot 'chat'.\n"
                "- 'rag' : si la question porte sur la mairie, les services municipaux, les projets de Trifouillis, le budget ou l'administration.\n"
                "- 'chat' : si c'est une salutation, un remerciement, ou une question d'ordre général sans lien avec la mairie."
            )
        }

        user_msg = {"role": "user", "content": prompt}

        response = client.chat.complete(model=model, messages=[query, user_msg])
        intent = response.choices[0].message.content.strip().lower()
        
        if "rag" in intent:
            return "rag"
        else:
            return "chat"
    except Exception as e:
        st.error(f"Erreur de classification : {e}")
        return "rag" #basculer sur rag par sécurité en cas d'échec

