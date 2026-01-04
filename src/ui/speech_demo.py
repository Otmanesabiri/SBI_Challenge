"""Streamlit demo component for TTS functionality

Provides a web interface to test text-to-speech features.
"""
import streamlit as st
import requests
import os

# API Configuration
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")


def tts_demo():
    """Text-to-Speech demo section"""
    st.subheader("🔊 Text-to-Speech (TTS)")
    
    # Language selection
    languages = {
        "fr": "🇫🇷 Français",
        "en": "🇬🇧 English", 
        "ar": "🇸🇦 العربية",
        "es": "🇪🇸 Español",
        "de": "🇩🇪 Deutsch"
    }
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        text_input = st.text_area(
            "Enter text to convert to speech:",
            value="Bienvenue au Maroc! Découvrez la beauté de ce pays.",
            height=100,
            key="tts_text"
        )
    
    with col2:
        selected_lang = st.selectbox(
            "Language",
            options=list(languages.keys()),
            format_func=lambda x: languages[x],
            key="tts_lang"
        )
        
        use_cache = st.checkbox("Use cache", value=True, key="tts_cache")
    
    if st.button("🎤 Generate Speech", key="tts_generate"):
        if not text_input.strip():
            st.warning("Please enter some text first.")
            return
            
        with st.spinner("Generating speech..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/tts/synthesize",
                    json={
                        "text": text_input,
                        "language": selected_lang,
                        "use_cache": use_cache
                    }
                )
                
                if response.status_code == 200:
                    # Save and play audio
                    audio_bytes = response.content
                    st.audio(audio_bytes, format="audio/wav")
                    st.success(f"Generated speech in {languages[selected_lang]}")
                    
                    # Download button
                    st.download_button(
                        label="📥 Download Audio",
                        data=audio_bytes,
                        file_name=f"speech_{selected_lang}.wav",
                        mime="audio/wav"
                    )
                else:
                    st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
                    
            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to API. Make sure the server is running.")
            except Exception as e:
                st.error(f"Error: {str(e)}")


def service_status():
    """Display TTS service status"""
    st.subheader("⚙️ Service Status")
    
    st.markdown("**TTS Service**")
    try:
        response = requests.get(f"{API_BASE_URL}/tts/health")
        if response.status_code == 200:
            data = response.json()
            if data.get("tts_available"):
                st.success("✅ Available")
                backend = data.get("backend", {})
                st.write(f"Backend: {backend.get('backend', 'Unknown')}")
            else:
                st.warning("⚠️ Unavailable")
        else:
            st.error("❌ Error")
    except Exception:
        st.error("❌ Cannot connect")


def main():
    """Main Streamlit app"""
    st.set_page_config(
        page_title="AI Travel Avatar - Speech Demo",
        page_icon="🗣️",
        layout="wide"
    )
    
    st.title("🗣️ AI Travel Avatar - Speech Demo")
    st.markdown("""
    Test the multi-language Text-to-Speech capabilities 
    of the AI Travel Avatar assistant.
    """)
    
    # Service status in sidebar
    with st.sidebar:
        service_status()
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("""
        This demo showcases:
        - **TTS**: Convert text to speech in multiple languages
        
        Supported languages:
        - 🇫🇷 French
        - 🇬🇧 English  
        - 🇸🇦 Arabic
        - 🇪🇸 Spanish
        - 🇩🇪 German
        """)
    
    tts_demo()


if __name__ == "__main__":
    main()
