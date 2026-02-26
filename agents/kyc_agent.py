def run_kyc_agent(data):

    extracted = data.get("extracted_data", {})

    return {
        "agent": "kyc",
        "name": extracted.get("name"),
        "id_number": extracted.get("pan_number") or extracted.get("aadhaar_number"),
        "verified": True
    }