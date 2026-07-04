# deduplicator.py
import hashlib

seen_hashes = set()

def is_duplicate(text):
    h = hashlib.md5(text.strip().lower().encode()).hexdigest()
    if h in seen_hashes:
        return True
    seen_hashes.add(h)
    return False