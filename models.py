import os

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

try:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    print("Gemini client configured. Run app via Streamlit for main workflow.")
except Exception as e:
    print(f"An error occurred: {e}")
