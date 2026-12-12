"""AI Exam Preparation Assistant - run with:  streamlit run app.py"""
import hmac

import streamlit as st

st.set_page_config(page_title="AI Exam Preparation Assistant", page_icon="🎓", layout="wide")

from core import config  # noqa: E402
from views import common, pages  # noqa: E402

common.apply_style()


def check_password() -> bool:
    password = config.get("APP_PASSWORD")
    if not password or st.session_state.get("unlocked"):
        return True
    entered = st.text_input("Password", type="password")
    if entered and hmac.compare_digest(entered.encode(), password.encode()):
        st.session_state.unlocked = True
        st.rerun()
    elif entered:
        st.error("Wrong password.")
    return False


if check_password():
    st.logo(common.logo_uri(config.app_name(), common.is_dark()), size="large")
    navigation = st.navigation(pages.PAGES)
    common.document_selector()
    if not config.api_key():
        st.warning("Add your GEMINI_API_KEY to the .env file, then restart the app.")
    navigation.run()
