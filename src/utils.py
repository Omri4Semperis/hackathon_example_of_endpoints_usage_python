from dotenv import load_dotenv
import os

load_dotenv()

def get_foundry_key():
    foundry_key = os.getenv("FOUNDRY_KEY")
    if not foundry_key:
        raise ValueError("FOUNDRY_KEY not found in environment variables.")
    return foundry_key