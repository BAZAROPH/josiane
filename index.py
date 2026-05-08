import os
import streamlit as st
from mistralai.client import Mistral
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.data_loader import load_documents
from utils.vector_store import get_embeddings, create_and_save_local_index

load_dotenv()

def run_indexing():
    client = Mistral(api_key=os.getenv("MISTRAL_API_KEY"))

    print("Lecture des fichiers de la mairie...")
    raw_documents = load_documents("./inputs")

    #Chunking
    print("Découpages des textes en segments...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", " ", ""]
    )

    #On tranforme les "Documents" langchain en liste de textes simples
    chunks = text_splitter.split_documents(raw_documents)
    texts = [doc.page_content for doc in chunks]
    print(f"Nombre de segments créés: {len(texts)}")
    embeddings = get_embeddings(texts, client)

    #Embeddings
    print("Genération de vecteurs via Mistral...")
    create_and_save_local_index(texts, embeddings)
    print("Terminé ! Josiane peut maintenant travailler.")


if __name__ == "__main__":
    run_indexing()

