# pdf_extractor.py
import pdfplumber
from pathlib import Path

RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/processed")

def extract_pdf_text(pdf_path: Path):
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            if text:
                pages.append({"page": page_number, "text": text})
    return pages

def process_all_pdfs():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for pdf_file in RAW_DIR.glob("*.pdf"):
        pages = extract_pdf_text(pdf_file)
        out_path = OUTPUT_DIR / f"{pdf_file.stem}.json"
        import json
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({"source": pdf_file.name, "pages": pages}, f, indent=2)
        print(f"Extracted {pdf_file.name}: {len(pages)} pages")

if __name__ == "__main__":
    process_all_pdfs()