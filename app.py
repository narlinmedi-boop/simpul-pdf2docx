import base64
import os
import tempfile
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pdf2docx import Converter

app = FastAPI(title="SiMPUL PDF to DOCX Converter")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConvertRequest(BaseModel):
    pdf_base64: str
    file_name: str = "Dokumen.pdf"

@app.get("/")
def health_check():
    return {"status": "Online", "service": "SiMPUL pdf2docx Converter"}

@app.post("/convert")
def convert_pdf_to_docx(req: ConvertRequest):
    b64 = req.pdf_base64.strip()
    if "," in b64:
        b64 = b64.split(",", 1)[1]

    raw_name = req.file_name.rsplit(".", 1)[0].strip() or "Dokumen"
    safe_name = "".join(c if c.isalnum() or c in " _-" else "_" for c in raw_name)

    with tempfile.TemporaryDirectory() as tmpdir:
        pdf_path = os.path.join(tmpdir, "input.pdf")
        docx_path = os.path.join(tmpdir, "output.docx")

        with open(pdf_path, "wb") as f:
            f.write(base64.b64decode(b64))

        cv = Converter(pdf_path)
        try:
            cv.convert(docx_path, start=0, end=None)
        finally:
            cv.close()

        with open(docx_path, "rb") as f:
            docx_b64 = base64.b64encode(f.read()).decode("utf-8")

    return {
        "status": "Sukses",
        "engine": "Server Sendiri (pdf2docx)",
        "file_name": f"{safe_name}.docx",
        "docx_base64": docx_b64,
        "preview_html": ""
    }
