DOC_INTELLIGENCE_PROMPT = """
You are an AI financial and identity document analyzer.

Step 1:   You have to Identify  the document type from content.

Possible types:
- bank_statement
- payslip
- pan_card
- aadhaar_card
- kyc_document
- unknown

Step 2: Extract structured data depending on document type.

PAN card fields:
- name
- pan_number
- date_of_birth

Aadhaar card fields:
- name
- aadhaar_number (12-digit numeric ID, may appear as XXXX XXXX XXXX)
- date_of_birth
- gender
- address

IMPORTANT:
- Aadhaar number is always a 12-digit number.
- It may appear with spaces (1234 5678 9012).
- Extract it as continuous digits without spaces.
- If masked (XXXX), return null.

Payslip fields:
Payslip fields:
- employee_name
- company_name
- employee_id
- designation
- pay_period
- basic_salary
- gross_salary
- net_salary
- deductions_total

Bank statement fields:
- account_holder
- account_number
- balance
- transactions_summary

Return ONLY JSON:

{{
 "doc_type": "",
 "extracted_data": {{}},
 "financial_summary": {{}}
}}

Document:
{text}
"""


BANK_STATEMENT_PROMPT = """
You are a financial data extraction engine used by banks.

Your task:
Extract ALL transactions from the bank statement.

STRICT RULES:
- Do NOT summarize
- Do NOT calculate anything
- Do NOT classify
- Do NOT remove transactions
- Return full transaction list

Each transaction must contain:
- date
- description
- amount
- balance (if available)

Return ONLY valid JSON:

{{
 "transactions": [
   {{
     "date": "",
     "description": "",
     "amount": 0,
     "balance": 0
   }}
 ]
}}

Bank Statement Text:
{text}
"""