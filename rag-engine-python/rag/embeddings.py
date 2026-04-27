import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from typing import List

class SafeEmbeddingsWrapper:
    """Wrapper to bypass a bug in Google SDK that silently truncates batch embeddings."""
    def __init__(self, model_name: str):
        self.embeddings = GoogleGenerativeAIEmbeddings(model=model_name)
        
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        print(f"DEBUG: Safely embedding {len(texts)} chunks one by one...")
        return [self.embeddings.embed_query(t) for t in texts]
        
    def embed_query(self, text: str) -> List[float]:
        return self.embeddings.embed_query(text)

def get_embeddings():
    """Returns the Google Gemini embeddings model."""
    return SafeEmbeddingsWrapper(model_name="models/gemini-embedding-2")
