"""The navigation menu."""
import streamlit as st

from . import chat, dashboard, history, important, mcq, notes, quiz, upload, voice

DASHBOARD = st.Page(dashboard.render, title="Dashboard", icon="🏠", url_path="home", default=True)
UPLOAD = st.Page(upload.render, title="Upload PDF", icon="📤", url_path="upload")
CHAT = st.Page(chat.render, title="AI Chatbot", icon="💬", url_path="chat")
NOTES = st.Page(notes.render, title="Notes Generator", icon="📝", url_path="notes")
MCQ = st.Page(mcq.render, title="MCQ Generator", icon="✅", url_path="mcq")
QUIZ = st.Page(quiz.render, title="Quiz", icon="🏆", url_path="quiz")
IMPORTANT = st.Page(important.render, title="Important Questions", icon="⭐", url_path="important")
VOICE = st.Page(voice.render, title="Voice Assistant", icon="🎙️", url_path="voice")
HISTORY = st.Page(history.render, title="Chat History", icon="🕘", url_path="history")

PAGES = [DASHBOARD, UPLOAD, CHAT, NOTES, MCQ, QUIZ, IMPORTANT, VOICE, HISTORY]
