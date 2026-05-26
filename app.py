import streamlit as st
import fitz
from paddleocr import PaddleOCR
import pandas as pd
from io import BytesIO
from PIL import Image
import os

st.title("OCR Bill Extractor")

# Initialize OCR only once
@st.cache_resource
def get_ocr():
    return PaddleOCR(use_angle_cls=True, lang='en', use_gpu=False, show_log=False)

ocr = get_ocr()

uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

if uploaded_file and st.button("Process"):
    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    doc = fitz.open("temp.pdf")
    results = []
    
    for page in doc:
        pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
        img_path = f"page_{page.number}.jpg"
        pix.save(img_path)
        
        ocr_result = ocr.ocr(img_path, cls=True)
        if ocr_result[0]:
            for line in ocr_result[0]:
                results.append(line[1][0])
        os.remove(img_path)
    
    df = pd.DataFrame(results, columns=["Extracted Text"])
    output = BytesIO()
    df.to_excel(output, index=False)
    st.download_button("Download Excel", output.getvalue(), "bills.xlsx")
