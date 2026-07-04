# metadata_manager.py
def extract_metadata(source_filename: str, page_num: int, chunk_id: int) -> dict:
    """
    Build metadata dict for a chunk.
    Tries to extract company name from filename.
    e.g. 'TCS_prep.pdf' → company: 'TCS'
    """
    name = source_filename.replace(".pdf", "").replace("_", " ").split()[0]

    return {
        "source":   source_filename,
        "page":     page_num,
        "chunk_id": chunk_id,
        "company":  name.upper()   # e.g. TCS, AMAZON, GOOGLE
    }