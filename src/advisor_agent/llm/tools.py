import logging
from .code_execution import execute
from typing import TypedDict, Any

class ToolSpec(TypedDict):
    name: str
    description: str
    parameters: dict[str, Any]


TOOL_SPECS: list[ToolSpec] = [
    {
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
            "required": ["code"],
        },
    }
]

FUNCTIONS = {"execute": execute}

def run_function(name: str, arguments: dict):
    function = FUNCTIONS.get(name)
    if function is None:
        logging.warning("Model attempted calling unknown function.")
        return {"error": "Unknown function"}

    logging.info(f'Running "{name}"...')
    logging.debug(f"Arguments: {arguments}")
    try:
        result = function(**arguments)
        logging.debug(f"Successful function call. Result: {result}")
        return result
    except Exception as exc:
        logging.info(f"Error: {exc}")
        return {"error": str(exc)}