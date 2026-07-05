import sys
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

import fitz  # PyMuPDF
from app.llm import generate_response


# ── Prompts ────────────────────────────────────────────────────────────────────

EXTRACT_PROMPT = """You are a resume parser. Extract the following fields 
from the resume text below.

Return ONLY a valid JSON object with these exact keys:
{{
    "name":     "student full name or Unknown",
    "cgpa":     "CGPA as float or null if not found",
    "backlogs": "number of backlogs as int, 0 if not mentioned",
    "skills":   ["list", "of", "technical", "skills"],
    "branch":   "engineering branch or Unknown",
    "college":  "college name or Unknown"
}}

Rules:
- For CGPA: look for patterns like 8.5, 8.5/10, 85%  (convert % to /10 scale)
- For skills: extract programming languages, frameworks, tools only
- Return ONLY the JSON, no explanation, no markdown backticks

Resume Text:
{resume_text}"""


ELIGIBILITY_PROMPT = """You are an AI Placement Assistant helping a student 
understand their placement eligibility.

Student Profile:
{profile}

Company Eligibility Data from our database:
{context}

Task:
1. List ALL companies the student is ELIGIBLE for (meets CGPA + backlog criteria)
2. List companies they are NOT eligible for and why
3. Identify skill gaps — skills the student is missing for top companies
4. Give 3 specific preparation recommendations based on their profile

Format your response clearly with these 4 sections using headers.
Be encouraging but honest."""


# ── PDF Extraction ─────────────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract text from uploaded PDF bytes using PyMuPDF."""
    doc  = fitz.open(stream=pdf_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text.strip()


# ── Profile Extraction ─────────────────────────────────────────────────────────

def extract_profile(resume_text: str) -> dict:
    """
    Use LLM to extract structured profile from resume text.

    Returns dict with: name, cgpa, backlogs, skills, branch, college
    """
    import json

    prompt   = EXTRACT_PROMPT.format(resume_text=resume_text[:3000])
    response = generate_response(prompt).strip()

    # Strip markdown fences if LLM adds them
    response = re.sub(r"```json|```", "", response).strip()

    try:
        profile = json.loads(response)

        # Normalize types
        if profile.get("cgpa") is not None:
            profile["cgpa"] = float(profile["cgpa"])
        else:
            profile["cgpa"] = None

        profile["backlogs"] = int(profile.get("backlogs", 0))

        if not isinstance(profile.get("skills"), list):
            profile["skills"] = []

        return profile

    except (json.JSONDecodeError, ValueError) as e:
        print(f"Profile extraction failed: {e}\nRaw: {response}")
        return {
            "name":     "Unknown",
            "cgpa":     None,
            "backlogs": 0,
            "skills":   [],
            "branch":   "Unknown",
            "college":  "Unknown"
        }


# ── Eligibility Analysis ───────────────────────────────────────────────────────

def analyze_eligibility(profile: dict) -> str:
    """
    Cross-reference student profile against placement data in ChromaDB.
    Returns a detailed eligibility analysis.
    """
    from src.retrieval.hybrid_retriever import hybrid_retrieve

    # Build targeted queries to get eligibility data
    queries = [
        "company eligibility criteria CGPA backlog requirements all companies",
        "placement package LPA all companies comparison",
        "technical skills required DSA system design interview topics"
    ]

    all_chunks = []
    seen       = set()

    for q in queries:
        chunks = hybrid_retrieve(q, top_k=3)
        for c in chunks:
            if c["text"] not in seen:
                seen.add(c["text"])
                all_chunks.append(c["text"])

    context = "\n\n".join(
        f"[Source {i+1}]\n{chunk}"
        for i, chunk in enumerate(all_chunks[:6])
    )

    profile_text = f"""
Name    : {profile.get('name', 'Unknown')}
CGPA    : {profile.get('cgpa', 'Not found')}
Backlogs: {profile.get('backlogs', 0)}
Skills  : {', '.join(profile.get('skills', [])) or 'None listed'}
Branch  : {profile.get('branch', 'Unknown')}
College : {profile.get('college', 'Unknown')}
""".strip()

    prompt = ELIGIBILITY_PROMPT.format(
        profile=profile_text,
        context=context
    )

    return generate_response(prompt)


# ── Main function ──────────────────────────────────────────────────────────────

def analyze_resume(pdf_bytes: bytes) -> dict:
    """
    Full resume analysis pipeline:
    1. Extract text from PDF
    2. Parse profile using LLM
    3. Check eligibility against ChromaDB data
    4. Return profile + analysis

    Returns:
        {
            "profile":  dict,   # extracted student profile
            "analysis": str,    # eligibility + recommendations
            "raw_text": str     # extracted resume text
        }
    """
    print("[Resume Analyzer] Extracting text from PDF...")
    raw_text = extract_text_from_pdf(pdf_bytes)

    if len(raw_text) < 50:
        return {
            "profile":  {},
            "analysis": "Could not extract text from this PDF. "
                        "Please ensure it's not a scanned image.",
            "raw_text": raw_text
        }

    print("[Resume Analyzer] Parsing profile...")
    profile = extract_profile(raw_text)
    print(f"[Resume Analyzer] Profile: {profile}")

    print("[Resume Analyzer] Analyzing eligibility...")
    analysis = analyze_eligibility(profile)

    return {
        "profile":  profile,
        "analysis": analysis,
        "raw_text": raw_text
    }