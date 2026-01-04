"""
Atlas Unified UI
Integrates Vision, RAG, STT, and TTS via the /dialogue/chat endpoint.
"""
import streamlit as st
import requests
import json
import base64
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Atlas - Assistant de Voyage", layout="wide", page_icon="🌍")

# Configuration
API_URL = "http://localhost:8000"

def get_base64_audio(audio_bytes):
    """Convert audio bytes to base64 string for HTML embedding"""
    return base64.b64encode(audio_bytes).decode()

def main():
    st.title("🌍 Atlas: Assistant de Voyage Maroc")
    
    # Session state initialization
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "context" not in st.session_state:
        st.session_state.context = {} # Store context like recognized monument
        
    # Sidebar for inputs
    with st.sidebar:
        st.header("Entrées Multimodales")
        
        # 1. Image Upload
        uploaded_image = st.file_uploader("📸 Photo (Monument)", type=["jpg", "jpeg", "png"])
        if uploaded_image:
            st.image(uploaded_image, caption="Image analysée", use_container_width=True)
            
        # 2. Audio Input
        audio_input = st.audio_input("🎤 Parler à Atlas")
        
    # Main Chat Area
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "audio" in msg:
                st.audio(msg["audio"], format="audio/wav")
            if "map_data" in msg:
                # Basic map visualization
                map_data = msg["map_data"]
                if "map_points" in map_data:
                    points = map_data["map_points"]
                    if points:
                        # Center on first point
                        start_coords = points[0]["coords"]
                        m = folium.Map(location=start_coords, zoom_start=14)
                        for p in points:
                            folium.Marker(
                                location=p["coords"], 
                                popup=p["name"],
                                tooltip=p["name"]
                            ).add_to(m)
                            
                        st_folium(m, height=300, width=500)


    # User Input (Text)
    text_input = st.chat_input("Écrivez votre message...")

    # Trigger logic if any input is present
    if text_input or audio_input or uploaded_image:
        
        # Determine source of input for display
        user_content_parts = []
        if uploaded_image:
            user_content_parts.append("📸 [Image]")
        if audio_input:
            user_content_parts.append("🎤 [Audio]")
        if text_input:
            user_content_parts.append(text_input)
            
        user_content = " + ".join(user_content_parts)
        
        # Add user message to UI
        user_msg_placeholder = st.empty()
        if user_content:
            st.session_state.messages.append({"role": "user", "content": user_content})
            with user_msg_placeholder.chat_message("user"):
                st.markdown(user_content)

        # Prepare request
        files = {}
        data = {
            "language": "fr",
            "context": json.dumps(st.session_state.context)
        }
        
        if text_input:
            data["text"] = text_input
            
        if uploaded_image:
            # We need to seek(0) to ensure we read from start
            uploaded_image.seek(0)
            files["image"] = (uploaded_image.name, uploaded_image.getvalue())
            
        if audio_input:
            audio_input.seek(0)
            files["audio"] = ("voice_input.wav", audio_input.getvalue())

        # Call API (Streaming)
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            audio_bytes = None
            
            try:
                # Use stream endpoint
                resp = requests.post(f"{API_URL}/dialogue/chat/stream", data=data, files=files, stream=True)
                
                if resp.status_code == 200:
                    for line in resp.iter_lines():
                        if line:
                            try:
                                chunk = json.loads(line.decode('utf-8'))
                                type_ = chunk.get("type")
                                content = chunk.get("content")
                                
                                if type_ == "transcription":
                                    # Update user message with transcription
                                    if audio_input:
                                        st.session_state.messages[-1]["content"] = f"🎤 {content}"
                                        with user_msg_placeholder.chat_message("user"):
                                            st.markdown(f"🎤 {content}")
                                            
                                elif type_ == "text_chunk":
                                    full_response += content
                                    message_placeholder.markdown(full_response + "▌")
                                    
                                elif type_ == "audio":
                                    # Audio path received
                                    import os
                                    if os.path.exists(content):
                                        with open(content, "rb") as f:
                                            audio_bytes = f.read()
                                        st.audio(audio_bytes, format="audio/wav", autoplay=True)
                                        
                                elif type_ == "vision":
                                    # Vision result
                                    pass
                                    
                            except json.JSONDecodeError:
                                pass
                    
                    message_placeholder.markdown(full_response)
                    
                    # Store in history
                    msg_data = {"role": "assistant", "content": full_response}
                    if audio_bytes:
                        msg_data["audio"] = audio_bytes
                    st.session_state.messages.append(msg_data)
                    
                else:
                    st.error(f"Erreur API: {resp.text}")
                        
            except Exception as e:
                st.error(f"Erreur de connexion: {e}")

if __name__ == "__main__":
    main()
