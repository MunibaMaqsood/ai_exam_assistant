import streamlit as st

from core import llm, pdf_processor, voice

from . import chat, common


def render():
    st.title("🎙️ Voice Assistant")
    st.caption("Record a question, then stop. Allow microphone access when your browser asks. "
               "Voice questions are saved to your current chat.")
    doc_ids = common.selected_documents()
    language = st.selectbox("Voice for spoken answers", list(voice.LANGUAGES))
    recording = st.audio_input("Record your question")
    if recording:
        data = recording.getvalue()
        digest = pdf_processor.file_hash(data)
        if digest != st.session_state.get("last_recording"):  # do not resend on every rerun
            text = common.run_safely("Transcribing…", llm.transcribe, data)
            if text == "[NO SPEECH]":
                st.warning("No speech detected. Please record again.")
            elif text:
                if result := chat.ask(text, doc_ids):
                    st.session_state.last_recording = digest
                    st.session_state.voice_turn = {"question": text, "answer": result[0],
                                                   "sources": result[1]}
                    st.session_state.pop("voice_audio", None)

    turn = st.session_state.get("voice_turn")
    if not turn:
        return
    with st.chat_message("user"):
        st.markdown(turn["question"])
    with st.chat_message("assistant"):
        st.markdown(turn["answer"])
        common.show_sources(turn["sources"])
    key = (turn["answer"], language)
    if st.session_state.get("voice_audio", (None,))[0] != key:
        audio = common.run_safely("Creating speech…", voice.speak,
                                  turn["answer"], voice.LANGUAGES[language])
        if audio:
            st.session_state.voice_audio = (key, audio)
    if st.session_state.get("voice_audio", (None,))[0] == key:
        st.audio(st.session_state.voice_audio[1], format="audio/mp3", autoplay=True)
