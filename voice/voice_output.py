import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

import os
import tempfile
from gtts import gTTS # type: ignore


def text_to_speech(text: str, lang: str = "en") -> str:
    """
    Convert text to speech and save as MP3.

    Args:
        text : text to speak
        lang : language code (default English)

    Returns:
        path to generated MP3 file
    """
    # Clean text — remove markdown symbols that sound weird when spoken
    clean = text.replace("**", "").replace("*", "")
    clean = clean.replace("#", "").replace("`", "")
    clean = clean.replace("→", "to").replace("•", "")

    # Truncate very long answers for speech (keep first 500 chars)
    if len(clean) > 500:
        clean = clean[:500] + "... For more details, please read the full answer."

    tts      = gTTS(text=clean, lang=lang, slow=False)
    tmp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".mp3",
        prefix="placement_tts_"
    )
    tts.save(tmp_file.name)
    return tmp_file.name


def speak_in_streamlit(text: str):
    """
    Render TTS audio player directly in Streamlit.
    Call this after generating an answer in ui.py.

    Usage in ui.py:
        from voice.voice_output import speak_in_streamlit
        speak_in_streamlit(result["answer"])
    """
    import streamlit as st

    audio_path = text_to_speech(text)

    with open(audio_path, "rb") as f:
        audio_bytes = f.read()

    st.audio(audio_bytes, format="audio/mp3")

    # Cleanup temp file
    try:
        os.remove(audio_path)
    except Exception:
        pass


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_text = (
        "TCS requires a minimum CGPA of 7.5 with no backlogs. "
        "The package offered is 4.1 LPA with a focus on DSA and System Design."
    )
    print("Generating speech...")
    path = text_to_speech(test_text)
    print(f"Audio saved to: {path}")

    # Play using pygame
    import pygame # type: ignore
    pygame.mixer.init()
    pygame.mixer.music.load(path)
    pygame.mixer.music.play()

    import time
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)

    os.remove(path)
    print("Done.")