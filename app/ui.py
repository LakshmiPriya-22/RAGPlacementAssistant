import sys
from pathlib import Path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

import streamlit as st
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
import io

from agent.agent         import run_agent
from voice.voice_output  import speak_in_streamlit
from app.resume_analyzer import analyze_resume

st.set_page_config(
    page_title="AI Placement Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background-color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    color: #1a1a2e !important;
}
[data-testid="stSidebar"] {
    background-color: #f5f7ff !important;
    border-right: 1px solid #dde3f5 !important;
}
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }

.hero {
    background: linear-gradient(120deg, #1a56db 0%, #7c3aed 100%);
    border-radius: 20px;
    padding: 28px 34px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 20px;
    box-shadow: 0 6px 30px rgba(26,86,219,0.2);
}
.hero-icon {
    font-size: 2.6rem;
    background: rgba(255,255,255,0.18);
    border-radius: 16px;
    width: 68px; height: 68px;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
}
.hero-title { font-size: 1.7rem; font-weight: 700; color: #fff; letter-spacing:-0.02em; }
.hero-sub   { font-size: 0.87rem; color: rgba(255,255,255,0.78); margin-top: 4px; }

.chips { display:flex; gap:10px; flex-wrap:wrap; margin-bottom:22px; }
.chip {
    background: #eef2ff;
    border: 1.5px solid #c7d2fe;
    border-radius: 999px;
    padding: 7px 16px;
    font-size: 0.78rem;
    color: #3730a3;
    font-weight: 600;
}

.user-row { display:flex; justify-content:flex-end; margin:10px 0; }
.user-bub {
    background: linear-gradient(135deg,#1a56db,#7c3aed);
    color:#fff;
    padding:12px 18px;
    border-radius:20px 20px 4px 20px;
    max-width:68%;
    font-size:0.92rem;
    line-height:1.55;
    box-shadow:0 3px 14px rgba(26,86,219,0.22);
}

.ai-row { display:flex; gap:12px; align-items:flex-start; margin:10px 0; }
.ai-av {
    width:38px; height:38px;
    background:linear-gradient(135deg,#1a56db,#7c3aed);
    border-radius:12px;
    display:flex; align-items:center; justify-content:center;
    font-size:17px; flex-shrink:0;
    box-shadow:0 2px 10px rgba(26,86,219,0.2);
}
.ai-bub {
    background:#f8f9ff;
    border:1.5px solid #e0e7ff;
    border-radius:4px 20px 20px 20px;
    padding:14px 18px;
    max-width:76%;
    font-size:0.92rem;
    line-height:1.65;
    color:#1a1a2e;
    box-shadow:0 2px 10px rgba(99,102,241,0.07);
}
.brow { display:flex; gap:6px; margin-top:8px; flex-wrap:wrap; }
.badge { font-size:0.7rem; font-weight:600; padding:3px 10px; border-radius:999px; }
.b-db      { background:#dcfce7; color:#166534; }
.b-compare { background:#ede9fe; color:#5b21b6; }
.b-web     { background:#fff7ed; color:#9a3412; }
.b-chat    { background:#f1f5f9; color:#475569; }
.b-rew     { background:#eff6ff; color:#1d4ed8; }

.inp-wrap {
    background:#f8f9ff;
    border:1.5px solid #e0e7ff;
    border-radius:18px;
    padding:18px 20px;
    margin-top:18px;
    box-shadow:0 2px 14px rgba(99,102,241,0.07);
}

[data-testid="stTextInput"] input {
    background:#ffffff !important;
    border:1.5px solid #c7d2fe !important;
    border-radius:12px !important;
    color:#1a1a2e !important;
    font-size:0.93rem !important;
    padding:13px 16px !important;
    font-family:'Inter',sans-serif !important;
}
[data-testid="stTextInput"] input:focus {
    border-color:#1a56db !important;
    box-shadow:0 0 0 3px rgba(26,86,219,0.12) !important;
}
[data-testid="stTextInput"] input::placeholder { color:#a0aec0 !important; }
[data-testid="stTextInput"] label { display:none !important; }

[data-testid="stButton"] > button {
    background:linear-gradient(135deg,#1a56db,#7c3aed) !important;
    color:#ffffff !important;
    border:none !important;
    border-radius:12px !important;
    font-weight:600 !important;
    font-size:0.9rem !important;
    padding:11px 24px !important;
    font-family:'Inter',sans-serif !important;
    box-shadow:0 3px 12px rgba(26,86,219,0.22) !important;
    transition:all 0.15s ease !important;
}
[data-testid="stButton"] > button:hover {
    box-shadow:0 5px 18px rgba(26,86,219,0.32) !important;
    transform:translateY(-1px) !important;
}

[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background:#eef2ff !important;
    border-radius:14px !important;
    padding:5px !important;
    border:none !important;
    gap:4px !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    background:transparent !important;
    color:#6366f1 !important;
    border-radius:10px !important;
    font-size:0.9rem !important;
    font-weight:500 !important;
    border:none !important;
    padding:9px 22px !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background:#ffffff !important;
    color:#1a56db !important;
    font-weight:700 !important;
    box-shadow:0 2px 8px rgba(99,102,241,0.14) !important;
}

.sb-card {
    background:#ffffff;
    border:1.5px solid #dde3f5;
    border-radius:14px;
    padding:14px 16px;
    margin-bottom:14px;
}
.sb-ttl {
    font-size:0.68rem; font-weight:700;
    text-transform:uppercase; letter-spacing:0.1em;
    color:#8896b3; margin-bottom:10px;
}
.sb-item {
    font-size:0.81rem; color:#374151;
    padding:6px 0;
    border-bottom:1px solid #f0f4ff;
    line-height:1.5;
}
.sb-item:last-child { border-bottom:none; padding-bottom:0; }

.empty { text-align:center; padding:70px 20px; }
.e-icon { font-size:3.8rem; margin-bottom:16px; }
.e-title { font-size:1.1rem; font-weight:700; color:#374151; margin-bottom:8px; }
.e-body { font-size:0.85rem; color:#6b7280; line-height:1.7; }

[data-testid="stMetric"] {
    background:#f8f9ff !important;
    border:1.5px solid #e0e7ff !important;
    border-radius:14px !important;
    padding:16px !important;
}
[data-testid="stMetricLabel"] {
    font-size:0.72rem !important; font-weight:700 !important;
    text-transform:uppercase !important; letter-spacing:0.06em !important;
    color:#6b7280 !important;
}
[data-testid="stMetricValue"] {
    font-size:1.4rem !important; font-weight:700 !important; color:#1a1a2e !important;
}

[data-testid="stExpander"] {
    background:#f8f9ff !important;
    border:1.5px solid #e0e7ff !important;
    border-radius:12px !important;
}
[data-testid="stExpander"] summary {
    color:#6366f1 !important; font-size:0.82rem !important; font-weight:600 !important;
}

[data-testid="stFileUploaderDropzone"] {
    background:#f8f9ff !important;
    border:2px dashed #c7d2fe !important;
    border-radius:14px !important;
}

[data-testid="stToggle"] label { color:#374151 !important; font-size:0.88rem !important; }
[data-testid="stAlert"] { border-radius:12px !important; font-size:0.86rem !important; }

::-webkit-scrollbar { width:5px; }
::-webkit-scrollbar-track { background:#ffffff; }
::-webkit-scrollbar-thumb { background:#c7d2fe; border-radius:4px; }
</style>
""", unsafe_allow_html=True)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "voice_enabled" not in st.session_state:
    st.session_state.voice_enabled = False

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.session_state.voice_enabled = st.toggle(
        "🔊 Read answers aloud",
        value=st.session_state.voice_enabled
    )
    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        from agent.agent import memory
        memory.clear()
        st.rerun()

    st.markdown("""
    <div style="margin-top:18px">
    <div class="sb-card">
        <div class="sb-ttl">💡 Try asking</div>
        <div class="sb-item">Which companies can I apply with 7.5 CGPA?</div>
        <div class="sb-item">Compare Amazon and Google packages</div>
        <div class="sb-item">What topics does TCS focus on?</div>
        <div class="sb-item">Bond-free companies above 30 LPA?</div>
        <div class="sb-item">Latest placement news 2025</div>
    </div>
    <div class="sb-card">
        <div class="sb-ttl">⚡ How it works</div>
        <div class="sb-item">🔍 Hybrid keyword + semantic search</div>
        <div class="sb-item">🏆 AI reranking for accuracy</div>
        <div class="sb-item">💾 Remembers last 5 messages</div>
        <div class="sb-item">🌐 Web search for latest news</div>
        <div class="sb-item">📄 Resume eligibility checker</div>
    </div>
    </div>
    """, unsafe_allow_html=True)

# Hero
st.markdown("""
<div class="hero">
    <div class="hero-icon">🎓</div>
    <div>
        <div class="hero-title">AI Placement Assistant</div>
        <div class="hero-sub">Instant answers on eligibility, packages, and interview prep</div>
    </div>
</div>
<div class="chips">
    <div class="chip">🏢 19 Companies</div>
    <div class="chip">⚡ Groq LLaMA 3.3 70B</div>
    <div class="chip">🔍 Hybrid Search</div>
    <div class="chip">💾 Memory Enabled</div>
    <div class="chip">📄 Resume Analyzer</div>
</div>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["💬   Chat Assistant", "📄   Resume Analyzer"])

with tab1:
    if not st.session_state.chat_history:
        st.markdown("""
        <div class="empty">
            <div class="e-icon">💬</div>
            <div class="e-title">Ask your first question</div>
            <div class="e-body">
                Find companies matching your CGPA, compare packages,<br>
                prep for interviews, or upload your resume for a full report.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for turn in st.session_state.chat_history:
            st.markdown(f'<div class="user-row"><div class="user-bub">{turn["user"]}</div></div>', unsafe_allow_html=True)

            route = turn.get("route", "db")
            bcls  = {"db":"b-db","compare":"b-compare","web":"b-web","chitchat":"b-chat"}.get(route,"b-db")
            rlbl  = {"db":"📚 Knowledge Base","compare":"⚖️ Comparison","web":"🌐 Web Search","chitchat":"💬 General"}.get(route, route)
            rew   = '<span class="badge b-rew">✏️ Question refined</span>' if turn.get("rewritten") and turn["rewritten"] != turn["user"] else ""

            st.markdown(f"""
            <div class="ai-row">
                <div class="ai-av">🤖</div>
                <div>
                    <div class="ai-bub">{turn["answer"]}</div>
                    <div class="brow"><span class="badge {bcls}">{rlbl}</span>{rew}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if turn.get("sources"):
                with st.expander("📚 View sources"):
                    for i, s in enumerate(turn["sources"], 1):
                        st.markdown(f"**Source {i}:**")
                        st.code(s[:300], language=None)

    st.markdown('<div class="inp-wrap">', unsafe_allow_html=True)
    c1, c2 = st.columns([6, 1])
    with c1:
        question = st.text_input("q", label_visibility="collapsed",
            placeholder="e.g. Which companies can I apply to with 7.8 CGPA?", key="q_input")
    with c2:
        audio = mic_recorder(start_prompt="🎤", stop_prompt="⏹", key="mic")
    c3, _ = st.columns([1, 5])
    with c3:
        send = st.button("🚀 Get Answer", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    if audio:
        try:
            r = sr.Recognizer()
            with sr.AudioFile(io.BytesIO(audio["bytes"])) as src:
                rec = r.record(src)
            question = r.recognize_google(rec)
            st.success(f"🎤 Heard: **{question}**")
        except Exception as e:
            st.error(f"Could not understand audio: {e}")

    if send and question:
        with st.spinner("Finding the best answer for you..."):
            result = run_agent(question)
        st.session_state.chat_history.append({
            "user": question, "answer": result["answer"],
            "route": result["route"], "tool": result["tool"],
            "rewritten": result.get("rewritten_query", question),
            "sources": result.get("sources", [])
        })
        if st.session_state.voice_enabled:
            speak_in_streamlit(result["answer"])
        st.rerun()

with tab2:
    st.markdown("""
    <div style="padding:8px 0 20px">
        <div style="font-size:1.15rem;font-weight:700;color:#1a1a2e;margin-bottom:6px">
            📄 Resume Eligibility Analyzer
        </div>
        <div style="font-size:0.86rem;color:#6b7280;line-height:1.65">
            Upload your resume to see which companies you qualify for,
            skill gaps, and what to prepare next.
        </div>
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader("Upload your resume (PDF only)", type=["pdf"])
    if uploaded:
        st.success(f"✅ **{uploaded.name}** ready")
        if st.button("🔍 Analyze My Resume"):
            with st.spinner("Checking eligibility across 19 companies..."):
                res     = analyze_resume(uploaded.read())
                profile = res["profile"]
                analysis= res["analysis"]

            st.markdown("#### 👤 Your Profile")
            c1,c2,c3,c4 = st.columns(4)
            cgpa = profile.get("cgpa")
            c1.metric("CGPA",     f"{cgpa}/10" if cgpa else "Not found")
            c2.metric("Backlogs", profile.get("backlogs", 0))
            c3.metric("Branch",   profile.get("branch","—"))
            c4.metric("College",  (profile.get("college") or "—")[:18])

            skills = profile.get("skills",[])
            if skills:
                st.markdown("**🛠️ Skills detected:**")
                st.markdown("  ".join(f"`{s}`" for s in skills))

            st.divider()
            st.markdown("#### 📊 Eligibility Report & Recommendations")
            st.markdown(analysis)
            if st.session_state.voice_enabled:
                speak_in_streamlit(analysis)