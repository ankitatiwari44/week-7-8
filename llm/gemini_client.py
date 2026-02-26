import google.generativeai as genai
import os
import time
from dotenv import load_dotenv
from google.api_core.exceptions import ResourceExhausted

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

MODEL_NAME = "gemini-2.5-flash"


def generate_content(prompt, retries=3):

    model = genai.GenerativeModel(MODEL_NAME)

    for attempt in range(retries):
        try:
            response = model.generate_content(prompt)
            return response.text

        except ResourceExhausted as e:
            wait_time = 15
            print(f"Quota hit. Waiting {wait_time}s before retry...")
            time.sleep(wait_time)

        except Exception as e:
            print("Gemini error:", str(e))
            return ""

    return ""