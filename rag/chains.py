from __future__ import annotations
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain.schema.runnable import RunnablePassthrough
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from utils import MODEL_NAME, docs2str


# --- LLM ---
def build_llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=MODEL_NAME,
        temperature=0,   # 👈 no need for convert_system_message_to_human anymore
    )


# --- Basic RAG chain (no chat history) ---
def basic_rag_chain(llm: ChatGoogleGenerativeAI, retriever):
    template = (
        "Answer the question **only** using the context below.\n\n"
        "{context}\n\n"
        "Question: {question}\n"
        "Answer:"
    )
    prompt = ChatPromptTemplate.from_template(template)
    chain = (
        {"context": retriever | docs2str, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain


# --- History-aware RAG chain (chat history support) ---
def history_aware_rag(llm: ChatGoogleGenerativeAI, retriever):
    contextualize_q_system_prompt = (
        "Given the chat history and the latest user question, rewrite the question "
        "so it stands alone without needing the prior messages. Do NOT answer it."
    )

    contextualize_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", contextualize_q_system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )

    history_aware_retriever = create_history_aware_retriever(
        llm, retriever, contextualize_prompt
    )

    qa_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "Answer the question using ONLY the context below:\n\n{context}"),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )

    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)
    rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)
    return rag_chain
