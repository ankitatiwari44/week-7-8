import json
import google.generativeai as genai
from llm.gemini_client import MODEL_NAME


def parse_payslip_with_vision(image):

    prompt = """
You are a payslip document analyzer.

Extract salary and employee information.

Return ONLY JSON.

{
  "document_type": "payslip",
  "fields": {
    "employee_name": null,
    "company_name": null,
    "employee_id": null,
    "designation": null,
    "pay_period": null,
    "gross_salary": null,
    "net_salary": null,
    "basic_salary": null,
    "hra": null,
    "deductions_total": null
  }
}
"""

    model = genai.GenerativeModel(MODEL_NAME)

    response = model.generate_content([image, prompt])

    if not response or not response.text:
        return {"document_type": "payslip", "fields": {}}

    text = response.text.strip()

    try:
        start = text.index("{")
        end = text.rindex("}") + 1
        return json.loads(text[start:end])
    except:
        return {"document_type": "payslip", "fields": {}}