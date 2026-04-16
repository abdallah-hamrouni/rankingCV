import os
import pdfplumber
import docx

def read_text_file(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().strip()

def read_pdf(path: str) -> str:
    text_parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            txt = page.extract_text() or ""
            if txt.strip():
                text_parts.append(txt)
    return "\n".join(text_parts).strip()

def read_docx(path: str) -> str:
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs if p.text.strip()]
    return "\n".join(parts).strip()

def load_document(path: str) -> str:
    ext = os.path.splitext(path.lower())[1]
    if not ext:
        raise ValueError("Le fichier n'a pas d'extension détectable.")
    
    if ext in [".txt", ".md"]:
        return read_text_file(path)
    if ext == ".pdf":
        return read_pdf(path)
    if ext == ".docx":
        return read_docx(path)
    raise ValueError(f"Extension non supportée: {ext}")