"""Streamlit UI for AI Travel Avatar (minimal integration)

This lightweight UI calls the local FastAPI endpoints.
"""
import streamlit as st
import requests
from pathlib import Path

try:
    # st.secrets raises if no secrets file is present; guard against that.
    API_URL = st.secrets.get("API_URL", "http://localhost:8000")
except Exception:
    API_URL = "http://localhost:8000"

st.set_page_config(page_title="AI Travel Avatar", layout="wide")

def main():
    st.title("🌍 AI Travel Avatar (minimal)")
    col1, col2, col3 = st.columns([2, 1, 2])

    with col2:
        st.header("📸 Reconnaissance")
        uploaded = st.file_uploader("Photo monument", type=["jpg", "png", "jpeg"])
        if uploaded:
            st.image(uploaded, width="stretch")
            if st.button("Identifier"):
                files = {"file": (uploaded.name, uploaded.getvalue())}
                try:
                    resp = requests.post(f"{API_URL}/vision/recognize", files=files)
                    st.json(resp.json())
                except Exception as e:
                    st.error(str(e))

    with col1:
        st.header("💬 Chat (RAG)")
        q = st.text_input("Posez votre question")
        if st.button("Envoyer") and q:
            try:
                resp = requests.post(f"{API_URL}/rag/ask", json={"question": q, "language": "fr"})
                st.json(resp.json())
            except Exception as e:
                st.error(str(e))

    with col3:
        st.header("🗺️ Itinéraire")
        monuments = st.multiselect("Monuments", ["tour_eiffel", "louvre", "arc_triomphe"])
        days = st.number_input("Jours", min_value=1, max_value=7, value=2)
        if st.button("Générer itinéraire"):
            try:
                resp = requests.post(f"{API_URL}/rag/itinerary", json={"monuments": monuments, "days": days})
                st.json(resp.json())
            except Exception as e:
                st.error(str(e))


if __name__ == "__main__":
    main()
