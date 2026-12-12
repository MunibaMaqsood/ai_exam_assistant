import streamlit as st

from core import database


def transcript(messages) -> str:
    return "\n\n".join(f"{'You' if m['role'] == 'user' else 'Assistant'}: {m['content']}"
                       for m in messages)


def render():
    from . import pages

    st.title("🕘 Chat History")
    conversations = database.list_conversations()
    if not conversations:
        st.info("No saved conversations yet.")
        return
    for c in conversations:
        with st.container(border=True):
            info, open_, save, delete = st.columns([5, 1, 1, 1])
            info.text(c["title"])
            info.caption(c["created"])
            if open_.button("Open", key=f"open{c['id']}"):
                st.session_state.conversation_id = c["id"]
                st.switch_page(pages.CHAT)
            save.download_button("Export", transcript(database.get_messages(c["id"])),
                                 f"chat_{c['id']}.txt", key=f"export{c['id']}")
            if delete.button("Delete", key=f"delc{c['id']}"):
                database.delete_conversation(c["id"])
                if st.session_state.get("conversation_id") == c["id"]:
                    st.session_state.conversation_id = None
                st.rerun()
    st.divider()
    confirm = st.checkbox("I want to delete ALL conversations")
    if st.button("Clear chat history", disabled=not confirm):
        database.clear_history()
        st.session_state.conversation_id = None
        st.session_state.pop("voice_turn", None)
        st.rerun()
