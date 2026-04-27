import os
import shutil
import uuid
import asyncio
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(override=True)

from rag.loader import load_docs
from rag.splitter import split_docs
from rag.retriever import init_vector_store, get_relevant_docs
from rag.generator import generate_answer, contextualize_query

app = FastAPI(title="WebDoc AI - RAG Engine")

class QueryRequest(BaseModel):
    question: str
    session_id: Optional[str] = "default"
    chat_history: Optional[list] = []

@app.post("/ask")
def ask_question(req: QueryRequest):
    try:
        session_id = req.session_id or "default"
        
        # Rewrite the question if there is chat history so Pinecone can find it
        standalone_question = contextualize_query(req.question, req.chat_history)
        print(f"DEBUG: Standalone question: {standalone_question}")
        
        context_docs = get_relevant_docs(standalone_question, session_id)
        
        if not context_docs:
            return {
                "answer": "I'm sorry, but I couldn't find anything related to that in the current document.",
                "context": []
            }
            
        answer = generate_answer(req.question, context_docs, req.chat_history)
        
        # Return answer and the sources used
        sources = [doc.page_content[:200] + "..." for doc in context_docs]
        return {"answer": answer, "context": sources}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        # Save temp file
        temp_dir = "test_docs"
        os.makedirs(temp_dir, exist_ok=True)
        file_path = os.path.join(temp_dir, file.filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Process Document
        docs = load_docs(file_path)
        print(f"DEBUG: Successfully extracted {len(docs)} pages/elements from the document.")
        chunks = split_docs(docs)
        print(f"DEBUG: Split the document into {len(chunks)} searchable chunks.")
        

        # Generate unique session ID for this document
        session_id = str(uuid.uuid4())
        
        result = init_vector_store(chunks, session_id)
        print(f"DEBUG: Finished indexing to Pinecone namespace {session_id}.")
        
        # Pinecone Serverless has an ingestion delay (eventual consistency).
        # We wait 5 seconds before telling the frontend it's ready to prevent immediate queries from failing.
        await asyncio.sleep(5)
        
        result["session_id"] = session_id
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class URLRequest(BaseModel):
    url: str

@app.post("/upload-url")
async def process_url(req: URLRequest):
    try:
        # Fetch the URL
        from rag.loader import load_url
        docs = load_url(req.url)
        print(f"DEBUG: Successfully extracted content from {req.url}.")
        chunks = split_docs(docs)
        print(f"DEBUG: Split the web page into {len(chunks)} searchable chunks.")
        
        # Generate unique session ID for this document
        session_id = str(uuid.uuid4())
        
        result = init_vector_store(chunks, session_id)
        print(f"DEBUG: Finished indexing URL to Pinecone namespace {session_id}.")
        
        # Pinecone Serverless has an ingestion delay (eventual consistency).
        await asyncio.sleep(5)
        
        result["session_id"] = session_id
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
