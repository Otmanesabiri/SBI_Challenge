"""Tests for TTS and STT modules"""
import pytest
import os
import tempfile
from pathlib import Path


class TestTTSEngine:
    """Tests for the TTS Engine"""
    
    def test_engine_initialization(self):
        """Test TTS engine initializes correctly"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        assert engine is not None
        assert engine.backend in ["coqui", "gtts", "pyttsx3", "placeholder"]
    
    def test_supported_languages(self):
        """Test getting supported languages"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        languages = engine.get_supported_languages()
        
        assert isinstance(languages, list)
        assert "fr" in languages
        assert "en" in languages
        assert "ar" in languages
    
    def test_language_info(self):
        """Test getting language display names"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        info = engine.get_language_info()
        
        assert isinstance(info, dict)
        assert info.get("fr") == "Français"
        assert info.get("en") == "English"
    
    def test_synthesize_french(self):
        """Test synthesizing French text"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        path = engine.synthesize("Bonjour, bienvenue au Maroc!", "fr")
        
        assert path is not None
        assert os.path.exists(path)
        assert path.endswith(".wav")
    
    def test_synthesize_english(self):
        """Test synthesizing English text"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        path = engine.synthesize("Hello, welcome to Morocco!", "en")
        
        assert path is not None
        assert os.path.exists(path)
    
    def test_synthesize_arabic(self):
        """Test synthesizing Arabic text"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        path = engine.synthesize("مرحبا بكم في المغرب", "ar")
        
        assert path is not None
        assert os.path.exists(path)
    
    def test_cache_hit(self):
        """Test that caching works correctly"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        text = "Test caching functionality"
        
        path1 = engine.synthesize(text, "en", use_cache=True)
        path2 = engine.synthesize(text, "en", use_cache=True)
        
        # Should return same path for cached content
        assert path1 == path2
    
    def test_cache_bypass(self):
        """Test bypassing cache"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        text = "Test cache bypass"
        
        path1 = engine.synthesize(text, "en", use_cache=True)
        path2 = engine.synthesize(text, "en", use_cache=False)
        
        # Both should exist
        assert os.path.exists(path1)
        assert os.path.exists(path2)
    
    def test_synthesize_stream(self):
        """Test synthesize returning bytes"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        audio_bytes = engine.synthesize_stream("Test stream", "en")
        
        assert isinstance(audio_bytes, bytes)
        assert len(audio_bytes) > 0
    
    def test_empty_text_raises(self):
        """Test that empty text raises ValueError"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        
        with pytest.raises(ValueError):
            engine.synthesize("", "en")
        
        with pytest.raises(ValueError):
            engine.synthesize("   ", "en")
    
    def test_unsupported_language_fallback(self):
        """Test fallback for unsupported language"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        # Should fallback to English
        path = engine.synthesize("Test text", "xyz")
        
        assert path is not None
        assert os.path.exists(path)
    
    def test_clear_cache(self):
        """Test clearing cache"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        
        # Generate some files
        engine.synthesize("Cache test 1", "en")
        engine.synthesize("Cache test 2", "fr")
        
        count = engine.clear_cache()
        assert count >= 2
    
    def test_backend_info(self):
        """Test getting backend information"""
        from src.tts.engine import TTSEngine
        
        engine = TTSEngine()
        info = engine.get_backend_info()
        
        assert isinstance(info, dict)
        assert "backend" in info
        assert "coqui_available" in info
        assert "gtts_available" in info


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
