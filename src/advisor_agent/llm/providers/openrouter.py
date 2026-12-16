import os
import json
import logging
from typing import cast, Any
from openai import OpenAI
from openai.types.chat import ChatCompletionToolParam, ChatCompletionMessageToolCallUnion

from ..config import MODEL, load_system_instruction
from ..tools import TOOL_SPECS, run_function

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

tools: list[ChatCompletionToolParam] = [
    {
        "type": "function",
        "function": cast(Any, spec),
    }
    for spec in TOOL_SPECS
]

def send_message(user_message: str, conversation: dict):
    if "messages" not in conversation:
        conversation["messages"] = []
        system_instruction = load_system_instruction()
        if system_instruction:
            conversation["messages"].append(
                {"role": "system", "content": system_instruction}
            )

    messages = conversation["messages"]
    messages.append({"role": "user", "content": user_message})

    while True:
        response = client.chat.completions.create(
            model=MODEL, messages=messages, tools=tools
        )
        message = response.choices[0].message
        messages.append(message.model_dump(exclude_none=True))

        if not message.tool_calls:
            return message.content

        for call in message.tool_calls:
            if call.type != "function":
                logging.warning(f"Received unimplemented call type ({call.type})")
                continue

            try:
                arguments = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                result = {"error": "Invalid JSON in tool arguments"}
            else:
                result = run_function(call.function.name, arguments)

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result),
            })