import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

import streamlit as st
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
import io

from agent.agent             import run_agent
from voice.voice_output      import speak_in_streamlit
from app.resume_analyzer     import analyze_resume

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Placement Assistant",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 AI Placement Assistant")

# ── Session state init ─────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "voice_enabled" not in st.session_state:
    st.session_state.voice_enabled = False

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["💬 Chat Assistant", "📄 Resume Analyzer"])


# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — CHAT
# ══════════════════════════════════════════════════════════════════════════════
with tab1:

    # Sidebar controls
    with st.sidebar:
        st.header("⚙️ Settings")

        st.session_state.voice_enabled = st.toggle(
            "🔊 Voice Output (TTS)",
            value=st.session_state.voice_enabled,
            help="Read answers aloud using text-to-speech"
        )

        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            # Also clear agent memory
            from agent.agent import memory
            memory.clear()
            st.success("Chat cleared!")

        st.divider()
        st.markdown("**How to use:**")
        st.markdown("- Type or speak your question")
        st.markdown("- Ask about company packages, eligibility, interview prep")
        st.markdown("- Ask follow-up questions — I remember context!")
        st.markdown("- Enable voice to hear answers spoken aloud")

    # ── Chat history display ───────────────────────────────────────────────────
    for turn in st.session_state.chat_history:
        with st.chat_message("user"):
            st.write(turn["user"])
        with st.chat_message("assistant"):
            st.write(turn["answer"])
            st.caption(f"🔧 Tool: {turn['tool']} | 🗺️ Route: {turn['route']}")

    # ── Input area ─────────────────────────────────────────────────────────────
    st.divider()
    col1, col2 = st.columns([3, 1])

    with col1:
        question = st.text_input(
            "Ask a question",
            placeholder="e.g. Which companies can I apply to with 7.5 CGPA?",
            key="text_input"
        )

    with col2:
        st.write("")
        st.write("")
        audio = mic_recorder(
            start_prompt="🎤 Record",
            stop_prompt="⏹ Stop",
            key="voice_input"
        )

    # ── Voice to text ──────────────────────────────────────────────────────────
    if audio:
        recognizer = sr.Recognizer()
        audio_file = io.BytesIO(audio["bytes"])
        try:
            with sr.AudioFile(audio_file) as source:
                recorded_audio = recognizer.record(source)
            question = recognizer.recognize_google(recorded_audio)
            st.success(f"🎤 You said: **{question}**")
        except Exception as e:
            st.error(f"Speech recognition error: {e}")

    # ── Generate answer ────────────────────────────────────────────────────────
    if st.button("🚀 Get Answer", type="primary") and question:

        with st.spinner("Thinking..."):
            result = run_agent(question)

        # Display answer
        with st.chat_message("assistant"):
            st.write(result["answer"])
            st.caption(
                f"🔧 Tool: {result['tool']} | "
                f"🗺️ Route: {result['route']}"
            )
            if result.get("rewritten_query") != question:
                st.caption(
                    f"✏️ Rewritten: *{result['rewritten_query']}*"
                )

        # Show sources if available
        if result.get("sources"):
            with st.expander("📚 View Sources"):
                for i, source in enumerate(result["sources"], 1):
                    st.markdown(f"**Source {i}:**")
                    st.text(source[:300])
                    st.divider()

        # TTS
        if st.session_state.voice_enabled:
            with st.spinner("Generating audio..."):
                speak_in_streamlit(result["answer"])

        # Store in chat history
        st.session_state.chat_history.append({
            "user":   question,
            "answer": result["answer"],
            "tool":   result["tool"],
            "route":  result["route"]
        })


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — RESUME ANALYZER
# ══════════════════════════════════════════════════════════════════════════════
with tab2:

    st.header("📄 Resume Eligibility Analyzer")
    st.markdown(
        "Upload your resume and get a personalized placement eligibility report — "
        "which companies you qualify for, skill gaps, and prep recommendations."
    )

    uploaded_file = st.file_uploader(
        "Upload your Resume (PDF only)",
        type=["pdf"],
        help="Your resume is processed locally and not stored anywhere."
    )

    if uploaded_file is not None:
        st.success(f"✅ Uploaded: {uploaded_file.name}")

        if st.button("🔍 Analyze Resume", type="primary"):

            with st.spinner("Reading your resume and checking eligibility..."):
                pdf_bytes = uploaded_file.read()
                result    = analyze_resume(pdf_bytes)

            profile  = result["profile"]
            analysis = result["analysis"]

            # ── Profile card ───────────────────────────────────────────────────
            st.subheader("👤 Extracted Profile")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Name",     profile.get("name",   "Unknown"))
                st.metric("Branch",   profile.get("branch", "Unknown"))

            with col2:
                cgpa = profile.get("cgpa")
                st.metric("CGPA",     f"{cgpa}/10" if cgpa else "Not found")
                st.metric("Backlogs", profile.get("backlogs", 0))

            with col3:
                st.metric("College",  profile.get("college", "Unknown"))
                skills = profile.get("skills", [])
                st.metric("Skills Found", len(skills))

            if skills:
                st.markdown("**🛠️ Skills Detected:**")
                st.write(" · ".join(f"`{s}`" for s in skills))

            st.divider()

            # ── Eligibility analysis ───────────────────────────────────────────
            st.subheader("📊 Eligibility Analysis & Recommendations")
            st.markdown(analysis)

            # ── TTS for analysis ───────────────────────────────────────────────
            if st.session_state.voice_enabled:
                with st.spinner("Generating audio summary..."):
                    speak_in_streamlit(analysis)