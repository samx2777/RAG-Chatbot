from __future__ import annotations
import sqlite3
from typing import List, Dict

DB_NAME = "rag_app.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Ensure chat history table exists."""
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS application_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            user_query TEXT,
            gpt_response TEXT,
            model TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def insert_application_logs(session_id: str, user_query: str, gpt_response: str, model: str):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO application_logs (session_id, user_query, gpt_response, model) VALUES (?, ?, ?, ?)",
        (session_id, user_query, gpt_response, model),
    )
    conn.commit()
    conn.close()


def get_chat_history(session_id: str) -> List[Dict[str, str]]:
    """
    Return chat history in LangChain-compatible format:
    [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_query, gpt_response FROM application_logs WHERE session_id = ? ORDER BY created_at ASC",
        (session_id,),
    )
    rows = cursor.fetchall()
    conn.close()

    messages: List[Dict[str, str]] = []
    for row in rows:
        messages.append({"role": "user", "content": row["user_query"]})
        messages.append({"role": "assistant", "content": row["gpt_response"]})
    return messages
