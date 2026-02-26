from evaluation.metrics import evaluate_confidence_metrics
from evaluation.classifier import classify_transactions
from evaluation.red_flags import detect_red_flags


def normalize_transactions(transactions):
    """
    Convert various bank formats into unified structure:
    {
        "date": "...",
        "description": "...",
        "amount": float,
        "balance": float or None
    }
    """

    normalized = []

    for txn in transactions:

        # Case-insensitive fetch
        date = txn.get("date") or txn.get("Date")
        description = txn.get("description") or txn.get("Description")

        debit = txn.get("Debit")
        credit = txn.get("Credit")
        amount = txn.get("amount")

        balance = txn.get("balance") or txn.get("Balance")

        # Handle NaN
        if debit == "NaN" or debit is None:
            debit = 0
        if credit == "NaN" or credit is None:
            credit = 0

        # Compute amount if not directly available
        if amount is None:
            if debit:
                amount = -float(debit)
            elif credit:
                amount = float(credit)
            else:
                amount = 0
        else:
            amount = float(amount)

        normalized.append({
            "date": str(date),
            "description": str(description),
            "amount": amount,
            "balance": float(balance) if balance not in [None, "NaN", ""] else None
        })

    return normalized


def run_bank_agent(data):

    extracted = data.get("extracted_data", {})
    raw_transactions = extracted.get("transactions", [])

    if not raw_transactions:
        return {
            "agent": "bank",
            "risk": "UNKNOWN",
            "message": "No transactions extracted"
        }

    # Normalize transactions
    transactions = normalize_transactions(raw_transactions)

    # Classification
    predictions = classify_transactions(transactions)

    if isinstance(predictions, dict) and "error" in predictions:
        return {
            "agent": "bank",
            "risk": "UNKNOWN",
            "classifier_error": predictions
        }

    # Metrics
    metrics = evaluate_confidence_metrics(predictions)

    # Red flags
    red_flag_result = detect_red_flags(predictions)
    red_flags = red_flag_result.get("red_flags", []) if isinstance(red_flag_result, dict) else []

    # Risk scoring
    risk_score = 0

    high_conf_coverage = metrics.get("high_confidence_coverage", 0)
    salary_rate = metrics.get("salary_high_confidence_rate", 0)
    negative_rate = metrics.get("negative_behavior_high_confidence_rate", 0)
    avg_conf = metrics.get("average_confidence", 0)
    red_flag_count = len(red_flags)

    if negative_rate > 0.25:
        risk_score += 4
    elif negative_rate > 0.15:
        risk_score += 3

    if salary_rate < 0.2:
        risk_score += 2

    if high_conf_coverage < 0.5:
        risk_score += 1

    if red_flag_count >= 3:
        risk_score += 4
    elif red_flag_count >= 1:
        risk_score += 2

    if avg_conf < 0.6:
        risk_score += 1

    # 🚨 Hard rule checks on normalized transactions
    for txn in transactions:
        desc = txn["description"].lower()

        if "bounce" in desc or "insufficient funds" in desc:
            risk_score += 5

        if "penalty" in desc:
            risk_score += 2

        if "unknown" in desc:
            risk_score += 2

        if "international" in desc:
            risk_score += 1

    # Final risk label
    if risk_score >= 8:
        risk = "HIGH"
    elif risk_score >= 4:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    return {
        "agent": "bank",
        "risk": risk,
        "risk_score": risk_score,
        "metrics": metrics,
        "red_flags": red_flags,
        "normalized_transactions": transactions,
        "predictions": predictions
    }