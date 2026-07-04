import re


def clean_text(text: str) -> str:
    """
    Clean extracted PDF text before chunking.
    Removes page markers, collapses whitespace, strips noise.
    """
    # Remove "11 ---" or "--- PAGE 11 ---" artifacts from pdf extraction
    text = re.sub(r"^\d+\s*---\s*", "", text)
    text = re.sub(r"---\s*PAGE\s*\d+\s*---", "", text)

    # Remove common PDF footer/header noise
    text = re.sub(r"Page \d+ of \d+", "", text)
    text = re.sub(r"©.*?\n", "", text)            # copyright lines
    text = re.sub(r"www\.\S+", "", text)          # URLs

    # Collapse excessive whitespace and newlines
    text = re.sub(r"\n{3,}", "\n\n", text)        # max 2 newlines
    text = re.sub(r"[ \t]+", " ", text)           # collapse spaces/tabs
    text = re.sub(r"\s+", " ", text)              # final collapse

    return text.strip()