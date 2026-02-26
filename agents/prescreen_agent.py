def prescreen(bank, payslip=None):

    if not bank:
        return {"decision": None}

    risk = bank.get("risk")

    if risk == "HIGH":
        return {"decision": "REJECT"}

    if risk == "MEDIUM":
        return {"decision": "REVIEW"}

    return {"decision": "APPROVE"}