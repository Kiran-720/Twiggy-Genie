
import os
from dotenv import load_dotenv
from google import genai

# Load API key from the project's .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not api_key or api_key == "YOUR_ACTUAL_GEMINI_KEY":
    raise ValueError("Gemini API key is missing. Check your .env file.")

# Connect to Gemini
client = genai.Client(api_key=api_key)

print("Connecting to Gemini...")

response = client.models.generate_content(
    model=model,
    contents="Introduce yourself as Twiggy Genie in one sentence."
)

print("\nGemini response:")
print(response.text)

print("\nGemini connection successful!")
