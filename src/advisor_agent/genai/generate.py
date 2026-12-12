from dotenv import load_dotenv
load_dotenv()

import os
import json
import logging
from google import genai

client = genai.Client()

MODEL = os.getenv("ADVISOR_MODEL_NAME")
SYSTEM_INSTRUCTION_PATH = os.getenv("SYSTEM_INSTRUCTION_PATH")

# Define your available functions
tools = [
    {
        "type": "function",
        "name": "execute",
        "description": "Safely runs a python snippet in a sandboxed environment and returns the result.",
        "parameters": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The code snippet to run."
                }
            },
            "required": ["code"]
        }
    }
]

import subprocess

def execute(code):
    with open("data/script.py", "w") as f:
        f.write(code)

    return subprocess.run(
        [
            "docker", "run", "--rm",
            "--network", "none",
            "--read-only",
            "--mount",
            "type=bind,source=" + __import__("os").path.abspath("data")
            + ",target=/data",
            "--workdir", "/data",
            "python:3.12",
            "python", "/data/script.py"
        ],
        capture_output=True,
        text=True,
        timeout=10
    )

# Map function names to Python implementations
FUNCTIONS = {
    "evaluate": execute
}

def send_message(user_message: str, conversation: dict | None = None):

    if conversation is None:
        conversation = {}

    request = {
        "model": MODEL,
        "input": user_message,
        "tools": tools
    }

    if conversation.get("last_interaction_id"):
        # Continue the existing conversation
        request["previous_interaction_id"] = (
            conversation["last_interaction_id"]
        )
    else:
        # Only set system instructions when starting
        # a new conversation
        if SYSTEM_INSTRUCTION_PATH is not None:
            with open(SYSTEM_INSTRUCTION_PATH, "r") as f:
                request["system_instruction"] = f.read()
        else:
            logging.warning("No system instruction path was provided. Running without instructions.")

    interaction = client.interactions.create(**request)

    # Process successive function calls
    while True:

        function_calls = [
            step for step in interaction.steps
            if step.type == "function_call"
        ]

        if not function_calls:
            break

        function_results = []

        for call in function_calls:

            function = FUNCTIONS.get(call.name)

            if function is None:
                result = {"error": "Unknown function"}
            else:
                try:
                    result = function(**call.arguments)
                except Exception as exc:
                    result = {"error": str(exc)}

            function_results.append({
                "type": "function_result",
                "name": call.name,
                "call_id": call.id,
                "result": [
                    {
                        "type": "text",
                        "text": json.dumps(result)
                    }
                ]
            })

        # Continue the same interaction
        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            tools=tools,
            input=function_results
        )

    conversation["last_interaction_id"] = interaction.id

    return interaction

if __name__ == "__main__":
    chat = send_message("gemini-3.1-flash", "You are a business advisor.").output_text

    response = chat.send_message("Can you take a look at the current structure of our data?")

    print(response.text)