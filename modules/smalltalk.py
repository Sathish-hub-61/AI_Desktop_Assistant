# modules/smalltalk.py
import random

GREET = ["Hello! How can I help you today?", "Hi there! What would you like me to do?", "Hey! I'm ready when you are."]
FALLBACK = [
    "I didn't get that — can you rephrase?",
    "I'm not sure about that. I can help with files, weather, news, and emails.",
    "Tell me to 'list files on desktop' or ask 'weather in Chennai' for example."
]
JOKES = [
    "Why did the computer show up at work late? It had a hard drive!",
    "Why do programmers prefer dark mode? Because light attracts bugs!"
]

def handle(text: str) -> str:
    t = text.lower()
    if any(g in t for g in ["hello","hi","hey","good morning","good evening"]):
        return random.choice(GREET)
    if "joke" in t:
        return random.choice(JOKES)
    if any(k in t for k in ["thanks","thank you","thx"]):
        return "You're welcome! Anything else I can help with?"
    return random.choice(FALLBACK)
