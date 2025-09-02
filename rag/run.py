from dotenv import load_dotenv
import uuid

from utils import ensure_dirs, banner, MODEL_NAME
from logging_utils import create_application_logs
from ingest import build_vectorstore
from chains import basic_rag_chain, history_aware_rag, build_llm
from db import init_db, insert_application_logs, get_chat_history


def main():
    load_dotenv()
    ensure_dirs()
    create_application_logs()
    init_db()

    banner("Starting Gemini 2.5 Pro RAG Chatbot")

    # Vectorstore + retriever
    vectorstore = build_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # Build LLM
    llm = build_llm()

    # Build both chains
    simple_chain = basic_rag_chain(llm, retriever)
    hist_chain = history_aware_rag(llm, retriever)

    session_id = str(uuid.uuid4())
    print(f"🆕 Session: {session_id}")
    print("\nType your question (or 'exit' to quit).\n")

    while True:
        user_q = input("You: ").strip()
        if user_q.lower() in {"exit", "quit", ":q"}:
            print("Goodbye! 👋")
            break

        persisted_history = get_chat_history(session_id)

        try:
            result = hist_chain.invoke(
                {
                    "input": user_q,
                    "chat_history": persisted_history,
                }
            )
            answer = result["answer"]

            print(f"Bot: {answer}\n")

            insert_application_logs(session_id, user_q, answer, MODEL_NAME)

        except Exception as e:
            print(f"[ERROR] {e}")


if __name__ == "__main__":
    main()
