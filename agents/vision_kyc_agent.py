import json
import google.generativeai as genai
from llm.gemini_client import MODEL_NAME

def parse_kyc_with_vision(image):

    prompt = """
You are a document understanding agent.

Tasks:
1. Identify the government ID type.
2. Extract all visible fields.
3. Return ONLY valid JSON.

JSON format:
{
  "document_type": "<identified type>",
  "fields": {
    "name": null,
    "aadhaar_number": null,
    "pan_number": null,
    "date_of_birth": null,
    "address": null
  }
}
"""

    model = genai.GenerativeModel(MODEL_NAME)

    response = model.generate_content([image, prompt])

    if not response or not response.text:
        return {"document_type": "unknown", "fields": {}}

    text = response.text.strip()

    try:
        start = text.index("{")
        end = text.rindex("}") + 1
        return json.loads(text[start:end])
    except:
        return {"document_type": "unknown", "fields": {}}