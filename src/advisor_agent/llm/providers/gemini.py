import json
from google import genai
from google.genai.interactions import Interaction

from ..config import MODEL, load_system_instruction
from ..tools import TOOL_SPECS, run_function

client = genai.Client()
tools = [{"type": "function", **spec} for spec in TOOL_SPECS]

def send_message(user_message: str, conversation: dict):
    request = {"model": MODEL, "input": user_message, "tools": tools}

    if conversation.get("last_interaction_id"):
        request["previous_interaction_id"] = conversation["last_interaction_id"]
    else:
        system_instruction = load_system_instruction()
        if system_instruction:
            request["system_instruction"] = system_instruction

    interaction: Interaction = client.interactions.create(**request)

    while True:
        function_calls = [s for s in interaction.steps if s.type == "function_call"]
        if not function_calls:
            break

        function_results = []
        for call in function_calls:
            result = run_function(call.name, call.arguments)
            function_results.append({
                "type": "function_result",
                "name": call.name,
                "call_id": call.id,
                "result": [{"type": "text", "text": json.dumps(result)}],
            })

        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            tools=tools,
            input=function_results,
        )

    conversation["last_interaction_id"] = interaction.id
    return interaction.output_text