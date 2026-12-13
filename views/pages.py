"""The navigation menu."""
import streamlit as st

from . import chat, dashboard, history, important, mcq, notes, quiz, upload, voice

DASHBOARD = st.Page(dashboard.render, title="Dashboard", url_path="home", default=True)
UPLOAD = st.Page(upload.render, title="Upload PDF", url_path="upload")
CHAT = st.Page(chat.render, title="AI Chatbot", url_path="chat")
NOTES = st.Page(notes.render, title="Notes Generator", url_path="notes")
MCQ = st.Page(mcq.render, title="MCQ Generator", url_path="mcq")
QUIZ = st.Page(quiz.render, title="Quiz", url_path="quiz")
IMPORTANT = st.Page(important.render, title="Important Questions", url_path="important")
VOICE = st.Page(voice.render, title="Voice Assistant", url_path="voice")
HISTORY = st.Page(history.render, title="Chat History", url_path="history")

PAGES = [DASHBOARD, UPLOAD, CHAT, NOTES, MCQ, QUIZ, IMPORTANT, VOICE, HISTORY]
