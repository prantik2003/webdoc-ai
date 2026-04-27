from langchain_community.document_loaders import (
    TextLoader, 
    PyMuPDFLoader,
    Docx2txtLoader,
    UnstructuredPowerPointLoader,
    UnstructuredExcelLoader,
    UnstructuredCSVLoader,
    UnstructuredFileLoader,
    WebBaseLoader
)

def load_docs(file_path: str):
    """Loads documents from a file path based on extension."""
    ext = file_path.lower()
    
    if ext.endswith('.pdf'):
        loader = PyMuPDFLoader(file_path)
    elif ext.endswith('.docx') or ext.endswith('.doc'):
        loader = Docx2txtLoader(file_path)
    elif ext.endswith('.pptx') or ext.endswith('.ppt'):
        loader = UnstructuredPowerPointLoader(file_path)
    elif ext.endswith('.xlsx') or ext.endswith('.xls'):
        loader = UnstructuredExcelLoader(file_path)
    elif ext.endswith('.csv'):
        loader = UnstructuredCSVLoader(file_path)
    elif ext.endswith('.txt') or ext.endswith('.md'):
        loader = TextLoader(file_path, encoding='utf-8')
    else:
        # Fallback for ANY other file type
        loader = UnstructuredFileLoader(file_path)
        
    return loader.load()

def load_url(url: str):
    """Loads documents from a web URL."""
    loader = WebBaseLoader(url)
    return loader.load()
