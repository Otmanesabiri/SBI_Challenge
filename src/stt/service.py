import speech_recognition as sr
import logging
from pathlib import Path
import os

logger = logging.getLogger(__name__)

class STTService:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        logger.info("STT Service initialized (SpeechRecognition)")

    def transcribe(self, audio_path: str, language: str = "fr-FR") -> str:
        """
        Transcribe audio file to text.
        """
        if not os.path.exists(audio_path):
            logger.error(f"Audio file not found: {audio_path}")
            return ""

        try:
            # Convert to wav if needed (SpeechRecognition prefers wav)
            # For now assume wav or compatible
            with sr.AudioFile(audio_path) as source:
                audio_data = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio_data, language=language)
                logger.info(f"Transcription: {text}")
                return text
        except sr.UnknownValueError:
            logger.warning("STT could not understand audio")
            return ""
        except sr.RequestError as e:
            logger.error(f"STT service error: {e}")
            return ""
        except Exception as e:
            logger.error(f"STT processing failed: {e}")
            return ""
