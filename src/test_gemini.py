
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Locate and load the project's .env file
project_root = Path(__file__).resolve().parent.parent
env_path = project_root / ".env"

load_dotenv(dotenv_path=env_path)

# Retrieve API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found.")

# Initialize Gemini client
client = genai.Client(api_key=api_key)

# Send a test prompt
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Explain what an LLM evaluator does in two sentences."
)

print("\nGemini response:")
print(response.text)
