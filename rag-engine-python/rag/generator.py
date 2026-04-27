import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def contextualize_query(question: str, chat_history: list = None) -> str:
    """Uses LLM to rewrite a follow-up question into a standalone question based on chat history."""
    if not chat_history:
        return question
        
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    
    # Format chat history
    history_str = ""
    for msg in chat_history[-4:]: # Only use last 4 messages to save tokens and context limit
        role = "User" if msg.get("role") == "user" else "AI"
        history_str += f"{role}: {msg.get('content')}\n"
        
    prompt = f"""Given the following conversation history and a follow-up question, rephrase the follow-up question to be a standalone question that can be understood without the history.
    If the follow-up question is already standalone, just return it exactly as is. DO NOT answer the question, just reformulate it if needed.
    
    Chat History:
    {history_str}
    
    Follow-up Question: {question}
    
    Standalone Question:"""
    
    response = llm.invoke(prompt)
    return response.content.strip()

def generate_answer(question: str, docs: list, chat_history: list = None):
    """Generates an answer based on the provided context docs and chat history."""
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    
    # Inject page numbers and source metadata into the context so the AI knows document length
    context_parts = []
    for doc in docs:
        source = doc.metadata.get('source', 'Unknown Document')
        page = doc.metadata.get('page', 'Unknown Page')
        context_parts.append(f"--- SOURCE: {source} | PAGE: {page} ---\n{doc.page_content}")
        
    context = "\n\n".join(context_parts)
    
    messages = [
        ("system", "You are an expert AI assistant. Answer the user's latest question based ONLY on the following context:\n\n{context}")
    ]
    
    if chat_history:
        for msg in chat_history[-4:]:
            role = "human" if msg.get("role") == "user" else "ai"
            messages.append((role, msg.get("content")))
            
    messages.append(("human", "{question}"))
    
    prompt = ChatPromptTemplate.from_messages(messages)
    
    chain = prompt | llm | StrOutputParser()
    
    return chain.invoke({"context": context, "question": question})
