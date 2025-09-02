from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uuid
import logging
import re

from utils import ensure_dirs, MODEL_NAME
from logging_utils import create_application_logs
from ingest import build_vectorstore
from chains import history_aware_rag, build_llm
from db import init_db, insert_application_logs, get_chat_history

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="API for RAG-based document Q&A system",
    version="1.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    session_id: str
    success: bool
    error: Optional[str] = None

class ChatHistoryResponse(BaseModel):
    messages: List[dict]
    session_id: str

# Global variables for initialized components
vectorstore = None
retriever = None
llm = None
hist_chain = None

def format_chat_response(raw_response: str) -> str:
    """
    Format the raw LLM response to be more organized and readable.
    """
    if not raw_response:
        return raw_response
    
    # Clean up common formatting issues
    formatted = raw_response.strip()
    
    # Remove excessive asterisks and markdown
    formatted = re.sub(r'\*\*+', '', formatted)
    formatted = re.sub(r'\*+', '', formatted)
    
    # Fix bullet points and lists
    formatted = re.sub(r'^\s*[-*]\s*', '• ', formatted, flags=re.MULTILINE)
    
    # Organize sections with proper headers
    formatted = re.sub(r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*):', r'**\1:**', formatted)
    
    # Fix spacing around colons
    formatted = re.sub(r'([^:]):([^:])', r'\1: \2', formatted)
    
    # Add proper line breaks for better readability
    formatted = re.sub(r'([.!?])\s+([A-Z])', r'\1\n\n\2', formatted)
    
    # Clean up multiple newlines
    formatted = re.sub(r'\n{3,}', '\n\n', formatted)
    
    # Handle comparison lists (vs. statements)
    formatted = re.sub(r'^\s*vs\.\s+', '• **vs.** ', formatted, flags=re.MULTILINE)
    
    # Add bullet points for lists that don't have them
    lines = formatted.split('\n')
    formatted_lines = []
    
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            formatted_lines.append('')
            continue
            
        # If line starts with a number or looks like a list item, add bullet
        if re.match(r'^\d+\.', line) or re.match(r'^[A-Z][a-z]+', line):
            if not line.startswith('•'):
                line = '• ' + line
        elif re.match(r'^[a-z]', line) and i > 0 and lines[i-1].strip():
            # If previous line exists and this line starts with lowercase, it might be a continuation
            if not line.startswith('•'):
                line = '  ' + line  # Indent continuation lines
        
        formatted_lines.append(line)
    
    formatted = '\n'.join(formatted_lines)
    
    # Final cleanup
    formatted = formatted.strip()
    
    # If response is too long, add section breaks
    if len(formatted) > 500:
        # Add section headers for better organization
        sections = formatted.split('\n\n')
        if len(sections) > 1:
            formatted = '\n\n---\n\n'.join(sections)
    
    return formatted

@app.on_event("startup")
async def startup_event():
    """Initialize the RAG system on startup."""
    global vectorstore, retriever, llm, hist_chain
    
    try:
        logger.info("Initializing RAG system...")
        
        # Initialize directories and database
        ensure_dirs()
        create_application_logs()
        init_db()
        
        # Build vectorstore and retriever
        logger.info("Building vectorstore...")
        vectorstore = build_vectorstore()
        retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
        
        # Build LLM
        logger.info("Building LLM...")
        llm = build_llm()
        
        # Build history-aware chain
        logger.info("Building RAG chain...")
        hist_chain = history_aware_rag(llm, retriever)
        
        logger.info("RAG system initialized successfully!")
        
    except Exception as e:
        logger.error(f"Failed to initialize RAG system: {e}")
        raise e

@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "RAG Chatbot API is running", "status": "healthy"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatMessage):
    """Main chat endpoint for Q&A."""
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Get chat history
        persisted_history = get_chat_history(session_id)
        
        # Process the question through RAG chain
        result = hist_chain.invoke({
            "input": request.message,
            "chat_history": persisted_history,
        })
        
        raw_answer = result["answer"]
        
        # Format the response for better presentation
        formatted_answer = format_chat_response(raw_answer)
        
        # Log the interaction (store original response for logging)
        insert_application_logs(session_id, request.message, raw_answer, MODEL_NAME)
        
        return ChatResponse(
            answer=formatted_answer,
            session_id=session_id,
            success=True
        )
        
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        return ChatResponse(
            answer="Sorry, I encountered an error processing your request.",
            session_id=request.session_id or str(uuid.uuid4()),
            success=False,
            error=str(e)
        )

@app.get("/api/chat/history/{session_id}", response_model=ChatHistoryResponse)
async def get_chat_history_endpoint(session_id: str):
    """Get chat history for a specific session."""
    try:
        history = get_chat_history(session_id)
        return ChatHistoryResponse(
            messages=history,
            session_id=session_id
        )
    except Exception as e:
        logger.error(f"Error retrieving chat history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat/new-session")
async def create_new_session():
    """Create a new chat session."""
    session_id = str(uuid.uuid4())
    return {"session_id": session_id, "message": "New session created"}

@app.get("/api/health")
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "components": {
            "vectorstore": vectorstore is not None,
            "llm": llm is not None,
            "chain": hist_chain is not None
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
