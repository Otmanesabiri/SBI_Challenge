
try:
    import speech_recognition as sr
    print("SpeechRecognition is available")
except ImportError:
    print("SpeechRecognition is NOT available")
