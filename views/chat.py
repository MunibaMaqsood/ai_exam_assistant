import streamlit as st

from core import database, rag

from . import common


def ask(question, doc_ids):
    """Answer a question and save both sides. Returns (answer, sources) or None."""
    conversation = st.session_state.get("conversation_id")
    history = database.get_messages(conversation) if conversation else []
    result = common.run_safely("Reading your material…", rag.answer, question, doc_ids, history)
    if result:  # save only successful exchanges, so history has no dangling questions
        if not conversation:
            conversation = st.session_state.conversation_id = database.create_conversation(question)
        database.add_message(conversation, "user", question)
        database.add_message(conversation, "assistant", *result)
    return result


def render():
    st.title("💬 AI Chatbot")
    if st.button("➕ New chat"):
        st.session_state.conversation_id = None
    conversation = st.session_state.get("conversation_id")
    for m in database.get_messages(conversation) if conversation else []:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            common.show_sources(m["sources"])
    doc_ids = common.selected_documents()
    if question := st.chat_input("Ask about your study material"):
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            if result := ask(question, doc_ids):
                st.markdown(result[0])
                common.show_sources(result[1])
