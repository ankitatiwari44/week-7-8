import io
import fitz  # PyMuPDF
import numpy as np
import cv2
import pytesseract
from PIL import Image
import pandas as pd


def preprocess_image_for_ocr(img):
    """
    Enhance contrast and readability for OCR.
    Helps detect Aadhaar digits clearly.
    """
    img_np = np.array(img)

    gray = cv2.cvtColor(img_np, cv2.COLOR_BGR2GRAY)

    # Increase contrast
    gray = cv2.equalizeHist(gray)

    # Thresholding for sharper digits
    thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)[1]

    return thresh


def ocr_image(img):
    """
    OCR with digit-priority config for Aadhaar extraction
    """
    processed = preprocess_image_for_ocr(img)

    text = pytesseract.image_to_string(
        processed,
        config="--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz:/ "
    )

    return text


def pdf_to_images(pdf_bytes):
    """
    Convert PDF pages to images
    """
    images = []
    pdf = fitz.open(stream=pdf_bytes, filetype="pdf")

    for page in pdf:
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        images.append(img)

    return images


def read_file(file_path):
    """
    Universal reader for:
    - CSV bank statements
    - PDF documents
    - Images (Aadhaar, PAN, Payslip)
    """

    if file_path.lower().endswith(".csv"):
        df = pd.read_csv(file_path)
        return {
            "doc_type": "bank_statement",
            "extracted_data": {
                "transactions": df.to_dict(orient="records")
            }
        }

    if file_path.lower().endswith(".pdf"):
        with open(file_path, "rb") as f:
            pdf_bytes = f.read()

        images = pdf_to_images(pdf_bytes)

        full_text = ""
        for img in images:
            full_text += ocr_image(img) + "\n"

        return full_text

    # image files
    img = Image.open(file_path).convert("RGB")
    text = ocr_image(img)

    return text