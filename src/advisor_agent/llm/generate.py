import os

def send_message(user_message: str, conversation: dict):
    match os.getenv("LLM_PROVIDER"):
        case "openrouter":
            from .providers.openrouter import send_message as send
        case _:
            from .providers.gemini import send_message as send
    return send(user_message, conversation)