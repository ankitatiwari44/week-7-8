import streamlit as st
from orchestrator import run_pipeline
import os

st.title("Document Analyzer")

file = st.file_uploader("Upload any financial document")

if file:

    path = f"temp_{file.name}"

    with open(path, "wb") as f:
        f.write(file.getbuffer())

    st.write("Processing...")

    result = run_pipeline(path)

    os.remove(path)

    st.subheader("Detected Document Type")
    st.write(result.get("doc_type"))

    st.subheader("Analysis")
    st.json(result.get("analysis"))

    decision = result.get("decision")

    if decision is not None:
        st.subheader("Decision")
        st.success(decision)

        st.subheader("Risk Explanation")

        analysis = result.get("analysis", {})
        extracted_data = analysis.get("extracted_data", {})
        transactions = extracted_data.get("transactions", [])

        st.write("Total Transactions:", len(transactions))

        metrics = result.get("metrics")
        if metrics:
            st.write("Metrics Summary")
            st.json(metrics)

        red_flags = result.get("red_flags")
        if red_flags:
            st.write("Red Flags Detected:", len(red_flags))
            st.json(red_flags)

        risk_score = result.get("risk_score")
        if risk_score is not None:
            st.write("Risk Score:", risk_score)

        normalized_txns = result.get("normalized_transactions")
        if normalized_txns:
            st.subheader("Normalized Transactions")
            st.dataframe(normalized_txns)

    else:
        st.info("Decision not applicable for this document type.")