# 🤖 Agent conversationnel Josiane

Assistant conversationnel destiné à aider les citoyens de la mairie de Trifouillis-sur-Loire.

---

# 📁 Structure du projet

```bash
project/
│
├── MistralChat.py
│   Script principal de l'application Streamlit
│
├── indexer.py
│   Script chargé de préparer la base de connaissances
│   (création de l’index pour la recherche vectorielle)
│
├── utils/
│   Dossier contenant les modules utilitaires
│
│   ├── config.py
│   │   Gestion de la configuration
│   │   (clés API, chemins de fichiers, variables d’environnement)
│   │
│   ├── data_loader.py
│   │   Chargement et préparation des documents sources
│   │
│   ├── vector_store.py
│   │   Gestion des embeddings et recherche dans l’index vectoriel (FAISS)
│   │
│   ├── database.py
│   │   Gestion de la base de données des feedbacks utilisateurs
│   │
│   └── logging_config.py
│       Configuration du système de logs
│
├── pages/
│   Dossier contenant les pages Streamlit additionnelles
│
├── requirements.txt
│   Liste des dépendances Python
│
└── .env
    Variables sensibles et clés API
```