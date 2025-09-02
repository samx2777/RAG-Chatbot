import os
import logging
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.vectorstores import FAISS
from utils import load_documents, get_env_variable

logger = logging.getLogger(__name__)

def build_vectorstore():
    """Load documents, create embeddings using Gemini, and save FAISS vectorstore."""
    docs_path = os.path.join(os.path.dirname(__file__), "docs")
    documents = load_documents(docs_path)

    # ✅ Use Gemini embeddings instead of OpenAI
    api_key = get_env_variable("GOOGLE_API_KEY")
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=api_key)

    vectorstore = FAISS.from_documents(documents, embeddings)
    faiss_path = os.path.join(os.path.dirname(__file__), "faiss_index")
    vectorstore.save_local(faiss_path)

    logger.info(f"Vectorstore built and saved at {faiss_path}")
    return vectorstore
