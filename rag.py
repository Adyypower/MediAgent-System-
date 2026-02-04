import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

load_dotenv()

# 1. Setup Embeddings (The "Translator" for text to numbers)
embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")

# Global variable to hold the database
vector_store = None

def process_pdf(file_path):
    """Reads PDF, chunks it, and saves to ChromaDB"""
    global vector_store
    
    # A. Load PDF
    loader = PyPDFLoader(file_path)
    docs = loader.load()
    
    # B. Split into chunks (so we don't hit token limits)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    
    # C. Store in Vector DB (In-Memory for Hackathon speed)
    vector_store = Chroma.from_documents(
        documents=splits, 
        embedding=embeddings,
        collection_name="medical_report"
    )
    return "PDF successfully analyzed and stored in memory."

def query_pdf(query: str):
    """Searches the PDF for relevant info"""
    global vector_store
    if not vector_store:
        return "No PDF has been uploaded yet."
    
    # Search for the 3 most relevant chunks
    results = vector_store.similarity_search(query, k=3)
    
    # Combine content
    context = "\n\n".join([doc.page_content for doc in results])
    return context