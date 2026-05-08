import os
import pandas as pd
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader

"""
Ce fichier a une seule mission : lire les fichiers sur le disque et les transformer en "objets Document" (du texte avec des métadonnées).
"""

def load_documents(root_dir="./inputs"):
    """
        Parcourt le dossier inputs par défaut et transforme chque fichier en liste de Documents
    """
    all_docs = []

    #os.walk permet de fouiller les sous dossiers
    for subdir, dirs, files in os.walk(root_dir):
        for file in files:
            file_path = os.path.join(subdir, file)

            #Cas 1: Le PDF
            if file.endswith(".pdf"):
                #PyPDFLoader lit le pdf page par page
                loader = PyPDFLoader(file_path)
                #.load() renvoie une liste d'objets Document(1 par page)
                all_docs.extend(loader.load())

            #Cas 2: Le word(.docx)
            elif file.endswith(".docx"):
                ##Docx2txtLoader extrait le texte brut du fichier word
                loader = Docx2txtLoader(file_path)
                all_docs.extend(loader.load())

            #Cas 3: Le CSV
            elif file.endswith(".csv"):
                ##On utilise Pandas
                df = pd.read_csv(file_path)

                #Tranformer le tableau en text, chaque ligne devient du text
                csv_as_text = df.to_string(index=False)
                
                #On crée manuellement un objet Document
                new_doc = Document(
                    page_content=csv_as_text,
                    metadata={"source": file_path}
                )
                all_docs.append(new_doc)

    return all_docs

