# modules/speech_engine.py
import speech_recognition as sr
import pyttsx3
import threading

class SpeechEngine:
    def __init__(self, tts_rate=170):
        # TTS
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty("rate", tts_rate)

        # STT recognizer
        self.recognizer = sr.Recognizer()
        # reduce ambient noise
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
        except Exception:
            # Microphone may be unavailable at import time; that's ok
            pass

        # lock for TTS so multiple calls don't overlap
        self._tts_lock = threading.Lock()

    def listen_once(self, timeout: int = 6, phrase_time_limit: int = 8) -> str:
        """Listens to the default microphone and returns transcribed text (Google online by default)."""
        with sr.Microphone() as source:
            audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        try:
            # Google recognizer -- requires internet but is accurate
            text = self.recognizer.recognize_google(audio)
            return text
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            # If API unreachable, optionally fallback to Sphinx if installed
            try:
                text = self.recognizer.recognize_sphinx(audio)
                return text
            except Exception:
                return ""

    def say(self, text: str):
        """Speak text synchronously."""
        with self._tts_lock:
            self.tts_engine.stop()
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
