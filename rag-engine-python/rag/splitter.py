from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_docs(docs):
    """Splits documents into smaller chunks for the vector store."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)
    
    # Bake structural metadata directly into the chunk text
    for chunk in chunks:
        source = chunk.metadata.get('source', 'Unknown Document')
        # Extract filename if source is a full path
        if '\\' in source or '/' in source:
            source = source.replace('\\', '/').split('/')[-1]
            
        page = chunk.metadata.get('page', 'Unknown Page')
        
        # Prepend to text so Pinecone and Reranker can see it
        chunk.page_content = f"Document: {source} | Page: {page}\n\n{chunk.page_content}"
        
    return chunks
