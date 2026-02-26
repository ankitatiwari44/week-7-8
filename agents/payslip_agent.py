def run_payslip_agent(data):

    extracted = data.get("extracted_data", {})

    gross_salary = extracted.get("gross_salary", 0)
    net_salary = extracted.get("net_salary", 0)

    # fallback if only one salary value exists
    salary = gross_salary if gross_salary else net_salary

    return {
        "agent": "payslip",
        "gross_salary": gross_salary,
        "net_salary": net_salary,
        "eligible": salary > 25000
    }