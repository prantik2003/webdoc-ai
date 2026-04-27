import os
from langchain_pinecone import PineconeVectorStore
from rag.embeddings import get_embeddings
from pinecone import Pinecone, ServerlessSpec
from flashrank import Ranker, RerankRequest
from langchain_core.documents import Document

# You should set PINECONE_API_KEY in your environment
INDEX_NAME = "documind-v2"

# Initialize the Ranker once globally so it doesn't reload on every query
try:
    ranker = Ranker(model_name="ms-marco-TinyBERT-L-2-v2", cache_dir="flashrank_cache")
except Exception as e:
    print(f"Warning: Flashrank failed to initialize: {e}")
    ranker = None

def init_vector_store(chunks, session_id: str = "default"):
    """Initializes the vector store with new chunks under a specific session namespace."""
    embeddings = get_embeddings()
    
    # Initialize Pinecone client to check/create index
    pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
    
    if INDEX_NAME not in pc.list_indexes().names():
        pc.create_index(
            name=INDEX_NAME,
            dimension=3072, # Gemini embedding dimension
            metric="cosine",
            spec=ServerlessSpec(
                cloud='aws',
                region='us-east-1' # Default, change if needed
            )
        )
    
    # Store documents in Pinecone under the specific namespace
    PineconeVectorStore.from_documents(
        chunks, 
        embeddings, 
        index_name=INDEX_NAME,
        namespace=session_id
    )
    return {"message": f"Successfully indexed {len(chunks)} chunks to namespace {session_id}."}

def get_relevant_docs(query: str, session_id: str = "default"):
    """Retrieves relevant documents for a query within a specific session namespace."""
    embeddings = get_embeddings()
    vectorstore = PineconeVectorStore(index_name=INDEX_NAME, embedding=embeddings, namespace=session_id)
    
    # Base Retriever: Pull a wide net of chunks (100)
    docs = vectorstore.similarity_search(query, k=100)
    
    if not docs:
        return []
        
    if not ranker:
        # Fallback if flashrank failed to load
        return docs[:15]
        
    # Reranker: Score the 100 chunks using standalone Flashrank
    passages = [
        {"id": i, "text": doc.page_content, "meta": doc.metadata} 
        for i, doc in enumerate(docs)
    ]
    
    rerankrequest = RerankRequest(query=query, passages=passages)
    results = ranker.rerank(rerankrequest)
    
    # Keep the top 15 highest-quality ones
    top_results = results[:15]
    
    # Convert back to Langchain Document objects
    final_docs = [
        Document(page_content=res["text"], metadata=res["meta"])
        for res in top_results
    ]
    
    return final_docs
