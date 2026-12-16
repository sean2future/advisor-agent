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

        response = send_message(user_message, conversation)

        if response is None:
            response = ""

        console.print("\nModel response:", style="#23d18b")

        console.print(Markdown(response))

        print()

if __name__ == "__main__":
    main()