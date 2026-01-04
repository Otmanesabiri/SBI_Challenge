"""TTS Engine with multi-language support using Coqui TTS

Supports French, English, and Arabic with automatic fallback to gTTS if Coqui unavailable.
"""
from pathlib import Path
import hashlib
import wave
import struct
import math
import os
from typing import Optional, Dict, List

# Try to import TTS libraries
COQUI_AVAILABLE = False
GTTS_AVAILABLE = False
PYTTSX3_AVAILABLE = False

try:
    from TTS.api import TTS
    COQUI_AVAILABLE = True
except ImportError:
    pass

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    pass

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    pass


class TTSEngine:
    """Multi-language Text-to-Speech engine with caching support"""
    
    # Language to Coqui model mapping
    COQUI_MODELS = {
        "en": "tts_models/multilingual/multi-dataset/xtts_v2",  # XTTS-v2 multilingue
        "fr": "tts_models/multilingual/multi-dataset/xtts_v2",  # XTTS-v2 avec meilleur français
        "ar": "tts_models/multilingual/multi-dataset/xtts_v2",
        "es": "tts_models/multilingual/multi-dataset/xtts_v2",
        "de": "tts_models/multilingual/multi-dataset/xtts_v2",
    }
    
    # Language display names
    LANGUAGE_NAMES = {
        "en": "English",
        "fr": "Français",
        "ar": "العربية",
        "es": "Español",
        "de": "Deutsch",
    }
    
    # gTTS language codes
    GTTS_LANGS = {
        "en": "en",
        "fr": "fr",
        "ar": "ar",
        "es": "es",
        "de": "de",
    }

    def __init__(self, cache_dir: str = None, use_gpu: bool = False):
        """Initialize TTS engine with optional GPU support
        
        Args:
            cache_dir: Directory to cache generated audio files
            use_gpu: Whether to use GPU for TTS (if available)
        """
        # Determine project root
        project_root = Path(__file__).resolve().parent.parent.parent
        
        if cache_dir is None:
            cache_dir = project_root / "models" / "tts_cache"
            
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.use_gpu = use_gpu
        self.tts_models: Dict[str, TTS] = {}
        self.backend = self._detect_backend()
        
        # Initialize pyttsx3 if needed
        self.pyttsx3_engine = None
        if self.backend == "pyttsx3" and PYTTSX3_AVAILABLE:
            try:
                self.pyttsx3_engine = pyttsx3.init()
            except Exception:
                pass

    def _detect_backend(self) -> str:
        """Detect available TTS backend"""
        if COQUI_AVAILABLE:
            return "coqui"
        elif GTTS_AVAILABLE:
            return "gtts"
        elif PYTTSX3_AVAILABLE:
            return "pyttsx3"
        else:
            return "placeholder"

    def _get_cache_key(self, text: str, language: str, voice: Optional[str] = None) -> str:
        """Generate unique cache key for text/language/voice combination"""
        content = f"{text}_{language}_{voice or 'default'}_{self.backend}"
        return hashlib.md5(content.encode()).hexdigest()

    def _load_coqui_model(self, language: str) -> Optional["TTS"]:
        """Load Coqui TTS model for specified language"""
        if not COQUI_AVAILABLE:
            return None
            
        if language in self.tts_models:
            return self.tts_models[language]
            
        model_name = self.COQUI_MODELS.get(language)
        if not model_name:
            # Fall back to English model
            model_name = self.COQUI_MODELS["en"]
            
        try:
            # Workaround for PyTorch 2.6+ weights_only=True default
            import torch
            if hasattr(torch.serialization, "add_safe_globals"):
                # Try to add safe globals if possible, but Coqui might need more
                # Alternatively, we can try to monkeypatch torch.load if we are desperate
                # But a cleaner way is to see if TTS allows passing weights_only=False
                pass
            
            # Monkeypatch torch.load to force weights_only=False for Coqui
            # This is a temporary fix for the PyTorch 2.6 security change
            original_load = torch.load
            def safe_load(*args, **kwargs):
                if 'weights_only' not in kwargs:
                    kwargs['weights_only'] = False
                return original_load(*args, **kwargs)
            torch.load = safe_load
            
            # Auto-accept CPML license for XTTS (non-commercial use)
            # Set environment variable to bypass interactive prompt
            os.environ['COQUI_TOS_AGREED'] = '1'
            
            tts = TTS(model_name=model_name, gpu=self.use_gpu)
            
            # Restore original torch.load
            torch.load = original_load
            
            self.tts_models[language] = tts
            return tts
        except Exception as e:
            print(f"Failed to load Coqui model for {language}: {e}")
            return None

    def _synthesize_coqui(self, text: str, language: str, output_path: str) -> bool:
        """Synthesize speech using Coqui TTS"""
        tts = self._load_coqui_model(language)
        if tts is None:
            return False
            
        try:
            model_name = self.COQUI_MODELS.get(language, "")
            
            # Handle XTTS-v2 multilingual model
            if "xtts_v2" in model_name.lower():
                # XTTS requires language code and can use speaker_wav for voice cloning
                # For now, use default speaker (no cloning)
                tts.tts_to_file(
                    text=text,
                    file_path=output_path,
                    language=language
                )
            # Handle multi-speaker models (like VCTK for English)
            elif tts.is_multi_speaker:
                # Default to a male speaker if available
                # p226 is a standard male voice in VCTK
                speaker = "p226" if "p226" in tts.speakers else tts.speakers[0]
                tts.tts_to_file(text=text, file_path=output_path, speaker=speaker)
            else:
                tts.tts_to_file(text=text, file_path=output_path)
            return True
        except Exception as e:
            print(f"Coqui TTS failed: {e}")
            return False

    def _synthesize_gtts(self, text: str, language: str, output_path: str) -> bool:
        """Synthesize speech using gTTS (Google Text-to-Speech)"""
        if not GTTS_AVAILABLE:
            return False
            
        lang_code = self.GTTS_LANGS.get(language, "en")
        try:
            tts = gTTS(text=text, lang=lang_code, slow=False)
            # gTTS outputs MP3, convert to WAV
            mp3_path = output_path.replace(".wav", ".mp3")
            tts.save(mp3_path)
            
            # Try to convert MP3 to WAV using pydub if available
            try:
                from pydub import AudioSegment
                audio = AudioSegment.from_mp3(mp3_path)
                audio.export(output_path, format="wav")
                os.remove(mp3_path)
            except ImportError:
                # Keep as MP3 if pydub not available
                os.rename(mp3_path, output_path)
            return True
        except Exception as e:
            print(f"gTTS failed: {e}")
            return False

    def _synthesize_pyttsx3(self, text: str, language: str, output_path: str) -> bool:
        """Synthesize speech using pyttsx3 (offline)"""
        if not PYTTSX3_AVAILABLE or self.pyttsx3_engine is None:
            return False
            
        try:
            # Map language codes to espeak voice names
            # espeak uses language codes like 'fr', 'en', 'ar', etc.
            lang_voice_map = {
                "fr": "french",
                "en": "english",
                "ar": "arabic",
                "es": "spanish",
                "de": "german",
            }
            
            voices = self.pyttsx3_engine.getProperty('voices')
            target_lang = lang_voice_map.get(language, "french")
            selected_voice = None
            
            # First pass: find voice matching the language
            for voice in voices:
                voice_id_lower = voice.id.lower()
                voice_name_lower = voice.name.lower() if voice.name else ""
                
                # Check if voice matches the target language
                if target_lang in voice_id_lower or target_lang in voice_name_lower or language in voice_id_lower:
                    # Prefer male voice if available
                    if 'm1' in voice_id_lower or 'male' in voice_name_lower or '+m' in voice_id_lower:
                        selected_voice = voice.id
                        break
                    elif selected_voice is None:
                        selected_voice = voice.id
            
            # Fallback: try to set language directly via espeak format
            if selected_voice is None:
                # espeak voice format: language+variant (e.g., "fr+m1" for French male)
                selected_voice = f"{language}+m1"
            
            self.pyttsx3_engine.setProperty('voice', selected_voice)
            self.pyttsx3_engine.save_to_file(text, output_path)
            self.pyttsx3_engine.runAndWait()
            return True
        except Exception as e:
            print(f"pyttsx3 failed: {e}")
            return False

    def _synthesize_placeholder(self, text: str, language: str, output_path: str) -> bool:
        """Generate placeholder audio (beep tones)"""
        duration_s = min(5.0, max(1.0, len(text) / 15.0))
        framerate = 22050
        amplitude = 16000
        n_frames = int(duration_s * framerate)
        
        # Different frequencies for different languages
        freq_map = {"fr": 220.0, "en": 260.0, "ar": 300.0, "es": 240.0, "de": 280.0}
        freq = freq_map.get(language, 250.0)

        with wave.open(output_path, "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(framerate)
            for i in range(n_frames):
                t = i / framerate
                # Add some variation to make it less monotonous
                envelope = math.exp(-t * 0.5) * 0.7 + 0.3
                value = int(amplitude * envelope * math.sin(2.0 * math.pi * freq * t))
                data = struct.pack('<h', max(-32767, min(32767, value)))
                wf.writeframesraw(data)
        return True

    def synthesize(
        self, 
        text: str, 
        language: str = "fr", 
        use_cache: bool = True,
        voice: Optional[str] = None
    ) -> str:
        """Synthesize speech from text
        
        Args:
            text: Text to convert to speech
            language: Language code (fr, en, ar, es, de)
            use_cache: Whether to use cached audio if available
            voice: Optional voice identifier (for future multi-voice support)
            
        Returns:
            Path to the generated audio file
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
            
        # Normalize language code
        language = language.lower().split("-")[0]  # Handle 'fr-FR' -> 'fr'
        if language not in self.get_supported_languages():
            language = "en"  # Default to English
            
        key = self._get_cache_key(text, language, voice)
        out_path = self.cache_dir / f"{key}.wav"
        
        # Return cached file if exists
        if use_cache and out_path.exists():
            return str(out_path)

        # Try synthesis with available backend
        success = False
        
        if self.backend == "coqui":
            success = self._synthesize_coqui(text, language, str(out_path))
            if not success and GTTS_AVAILABLE:
                success = self._synthesize_gtts(text, language, str(out_path))
                
        elif self.backend == "gtts":
            success = self._synthesize_gtts(text, language, str(out_path))
            
        elif self.backend == "pyttsx3":
            success = self._synthesize_pyttsx3(text, language, str(out_path))
            
        # Fallback to placeholder
        if not success:
            self._synthesize_placeholder(text, language, str(out_path))
            
        return str(out_path)

    def synthesize_stream(self, text: str, language: str = "fr") -> bytes:
        """Synthesize and return audio as bytes for streaming
        
        Args:
            text: Text to convert to speech
            language: Language code
            
        Returns:
            Audio data as bytes
        """
        audio_path = self.synthesize(text, language)
        with open(audio_path, "rb") as f:
            return f.read()

    def clear_cache(self) -> int:
        """Clear all cached audio files
        
        Returns:
            Number of files deleted
        """
        count = 0
        for pattern in ["*.wav", "*.mp3"]:
            for f in self.cache_dir.glob(pattern):
                try:
                    f.unlink()
                    count += 1
                except Exception:
                    pass
        return count

    def get_cache_size(self) -> int:
        """Get total size of cached files in bytes"""
        total = 0
        for pattern in ["*.wav", "*.mp3"]:
            for f in self.cache_dir.glob(pattern):
                try:
                    total += f.stat().st_size
                except Exception:
                    pass
        return total

    def get_supported_languages(self) -> List[str]:
        """Get list of supported language codes"""
        return list(self.LANGUAGE_NAMES.keys())

    def get_language_info(self) -> Dict[str, str]:
        """Get language codes with display names"""
        return self.LANGUAGE_NAMES.copy()

    def get_backend_info(self) -> Dict[str, any]:
        """Get information about the current TTS backend"""
        return {
            "backend": self.backend,
            "coqui_available": COQUI_AVAILABLE,
            "gtts_available": GTTS_AVAILABLE,
            "pyttsx3_available": PYTTSX3_AVAILABLE,
            "gpu_enabled": self.use_gpu,
        }


if __name__ == "__main__":
    # Test the engine
    engine = TTSEngine()
    print(f"Backend: {engine.backend}")
    print(f"Supported languages: {engine.get_supported_languages()}")
    
    # Test synthesis
    path = engine.synthesize("Bonjour, bienvenue au Maroc!", "fr")
    print(f"Generated: {path}")
    
    path = engine.synthesize("Hello, welcome to Morocco!", "en")
    print(f"Generated: {path}")
