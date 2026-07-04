import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))


import streamlit as st
from streamlit_mic_recorder import mic_recorder
from agent.agent import run_agent
import speech_recognition as sr
import io

st.set_page_config(
    page_title="AI Placement Assistant",
    layout="wide"
)

st.title("🎓 AI Placement Assistant")

# Text Input
question = st.text_input("Ask a question")

# Voice Button
audio = mic_recorder(
    start_prompt="🎤 Start Recording",
    stop_prompt="⏹ Stop Recording",
    key="voice"
)

# Convert speech to text
if audio:
    recognizer = sr.Recognizer()

    audio_file = io.BytesIO(audio["bytes"])

    with sr.AudioFile(audio_file) as source:
        recorded_audio = recognizer.record(source)

    try:
        question = recognizer.recognize_google(recorded_audio)

        st.success(f"You said: {question}")

    except Exception as e:
        st.error(f"Speech Recognition Error: {e}")

# Generate Answer
if st.button("Generate Answer") and question:

    with st.spinner("Thinking..."):

        result = run_agent(question)

        st.subheader("Tool Used")
        st.info(result["tool"])

        st.subheader("Answer")
        st.write(result["answer"])