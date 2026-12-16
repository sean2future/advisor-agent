from dotenv import load_dotenv
load_dotenv()

import os
import logging

adv_model_var = os.getenv("ADVISOR_MODEL_NAME")
if adv_model_var is None:
    raise Exception("Model unspecified. Please define the model in the .env file or in the current terminal session.")
MODEL: str = adv_model_var

SYSTEM_INSTRUCTION_PATH = os.getenv("SYSTEM_INSTRUCTION_PATH")

def load_system_instruction():
    if SYSTEM_INSTRUCTION_PATH is None:
        logging.warning("No system instruction path was provided. Running without instructions.")
        return None
    with open(SYSTEM_INSTRUCTION_PATH, "r") as f:
        return f.read()