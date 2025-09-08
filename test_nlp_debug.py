# test_nlp_debug.py
from modules.nlp_engine import NLPEngine

def test_nlp_responses():
    nlp = NLPEngine()
    test_inputs = [
        "hello",
        "add task buy groceries tomorrow at 5pm",
        "list my tasks",
        "calculate 2 + 3 * 4",
        "convert 100 celsius to fahrenheit",
        "search python programming",
        "open calculator app",
        "shutdown"
    ]
    for text in test_inputs:
        reply, intent = nlp.handle(text)
        print(f"Input: {text}")
        print(f"Reply: {reply}")
        print(f"Intent: {intent}")
        print("-" * 40)

if __name__ == "__main__":
    test_nlp_responses()
