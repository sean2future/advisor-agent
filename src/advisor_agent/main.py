from .setup_logging import configure_logging

configure_logging()

from .llm.generate import send_message
from .llm.config import MODEL

def main():
    from rich.console import Console
    from rich.markdown import Markdown

    console = Console()

    conversation = {}

    while True:
        console.print(f"{MODEL} ", end="", style="#23d18b")

        user_message = input()

        try:
            response = send_message(user_message, conversation)
        except Exception as e:
            print(f"\n[ERROR] Failed to contact the LLM: {e}")
            print("Your conversation is still available. Try again.")
            continue

        if response is None:
            response = ""

        console.print("\nModel response:", style="#23d18b")

        console.print(Markdown(response))

        print()

if __name__ == "__main__":
    main()