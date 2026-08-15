import os
from dotenv import load_dotenv
from google import genai


# Load variables from .env
load_dotenv()


# Create Gemini client
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# Send a simple test request
response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents="Explain telecom customer churn in one sentence."
)


print(response.text)