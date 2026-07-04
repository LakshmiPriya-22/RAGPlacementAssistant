

# To this (since chunk_generator.py is already inside src/ingestion/chunking/):
import json
import sys
from pathlib import Path
# NEW (2 levels up — now src/chunking/)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from src.ingestion.text_cleaner import clean_text
from src.ingestion.deduplicator import is_duplicate

PROCESSED_DIR = ROOT_DIR / "data" / "processed"
OUTPUT_FILE   = ROOT_DIR / "data" / "chunks" / "chunks.json"

CHUNK_SIZE    = 1000   # characters (~200-250 tokens)
CHUNK_OVERLAP = 200


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping fixed-size chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def build_chunks():
    all_chunks = []
    chunk_id   = 0

    json_files = list(PROCESSED_DIR.glob("*.json"))
    if not json_files:
        print(f"No JSON files found in {PROCESSED_DIR}. Run pdf_extractor.py first.")
        return

    for json_file in json_files:
        with open(json_file, "r", encoding="utf-8") as f:
            doc = json.load(f)

        source = doc["source"]
        pages  = doc["pages"]

        print(f"Processing: {source} ({len(pages)} pages)")

        for page in pages:
            page_num  = page["page"]
            raw_text  = page["text"]

            cleaned = clean_text(raw_text)

            if len(cleaned) < 50:
                continue

            for piece in chunk_text(cleaned):
                piece = piece.strip()

                if len(piece) < 50:
                    continue

                if is_duplicate(piece):
                    continue

                all_chunks.append({
                    "id": f"chunk_{chunk_id}",
                    "text": piece,
                    "metadata": {
                        "source":   source,
                        "page":     page_num,
                        "chunk_id": chunk_id
                    }
                })
                chunk_id += 1

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, indent=2)

    print(f"\n✅ {len(all_chunks)} chunks created from {len(json_files)} PDF(s).")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    build_chunks()