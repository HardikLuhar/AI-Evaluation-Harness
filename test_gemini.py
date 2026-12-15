from dotenv import load_dotenv
from google import genai
import os

# Load variables from .env
load_dotenv()

# Read API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Send a test question
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="What is 15 multiplied by 8? Answer only with the number."
)

print("Gemini Response:")
print(response.text)