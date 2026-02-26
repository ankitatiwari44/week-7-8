import json
import os

from utils.file_reader import read_file
from utils.image_loader import load_image_from_bytes, pdf_to_images
from llm.gemini_client import generate_content
from llm.prompts import DOC_INTELLIGENCE_PROMPT, BANK_STATEMENT_PROMPT
from agents.bank_agent import run_bank_agent
from agents.prescreen_agent import prescreen
from agents.vision_kyc_agent import parse_kyc_with_vision
from agents.vision_payslip_parser import parse_payslip_with_vision
from database.db import save_to_db


def clean_llm_output(text):
    return text.replace("```json", "").replace("```", "").strip()


def classify_document_with_vision(image):
    classification_prompt = """
Identify the document type only.

Possible:
- aadhaar_card
- pan_card
- payslip
- bank_statement
- unknown

Return ONLY valid JSON:
{"document_type": ""}
"""

    response = generate_content([image, classification_prompt])
    cleaned = clean_llm_output(response)

    try:
        return json.loads(cleaned).get("document_type", "unknown").lower()
    except:
        return "unknown"


def run_pipeline(file_path):

    ext = file_path.lower()


    if ext.endswith(".csv"):
        data = read_file(file_path)
        bank_result = run_bank_agent(data)
        decision_data = prescreen(bank_result)

        final = {
            "doc_type": "bank_statement",
            "analysis": data,
            "decision": decision_data.get("decision"),
            "metrics": bank_result.get("metrics"),
            "red_flags": bank_result.get("red_flags"),
            "risk_score": bank_result.get("risk_score"),
            "normalized_transactions": bank_result.get("normalized_transactions")
        }

        save_to_db(final)
        return final


    if ext.endswith((".png", ".jpg", ".jpeg", ".webp", ".pdf")):

        with open(file_path, "rb") as f:
            file_bytes = f.read()

        if ext.endswith(".pdf"):
            images = pdf_to_images(file_bytes)
        else:
            images = [load_image_from_bytes(file_bytes)]

        first_image = images[0]

        # Step 1: Classification FIRST
        doc_type = classify_document_with_vision(first_image)


        if doc_type in ["aadhaar_card", "pan_card"]:

            kyc_result = parse_kyc_with_vision(first_image)

            final = {
                "doc_type": doc_type,
                "analysis": {
                    "doc_type": doc_type,
                    "extracted_data": kyc_result.get("fields", {}),
                    "financial_summary": {}
                },
                "decision": None
            }

            save_to_db(final)
            return final

        if doc_type == "payslip":

            payslip_result = parse_payslip_with_vision(first_image)

            final = {
                "doc_type": "payslip",
                "analysis": {
                    "doc_type": "payslip",
                    "extracted_data": payslip_result.get("fields", {}),
                    "financial_summary": {}
                },
                "decision": None
            }

            save_to_db(final)
            return final

        if doc_type == "bank_statement":

            text = read_file(file_path)

            bank_prompt = BANK_STATEMENT_PROMPT.format(text=text[:7000])
            bank_response = generate_content(bank_prompt)
            cleaned_bank = clean_llm_output(bank_response)

            try:
                bank_data = json.loads(cleaned_bank)
            except:
                bank_data = {"transactions": []}

            parsed = {
                "doc_type": "bank_statement",
                "extracted_data": {
                    "transactions": bank_data.get("transactions", [])
                },
                "financial_summary": {}
            }

            bank_result = run_bank_agent(parsed)
            decision_data = prescreen(bank_result)

            final = {
                "doc_type": "bank_statement",
                "analysis": parsed,
                "decision": decision_data.get("decision"),
                "metrics": bank_result.get("metrics"),
                "red_flags": bank_result.get("red_flags"),
                "risk_score": bank_result.get("risk_score"),
                "normalized_transactions": bank_result.get("normalized_transactions")
            }

            save_to_db(final)
            return final


        final = {
            "doc_type": "unknown",
            "analysis": {},
            "decision": None
        }

        save_to_db(final)
        return final


    return {
        "doc_type": "unsupported",
        "analysis": {},
        "decision": None
    }