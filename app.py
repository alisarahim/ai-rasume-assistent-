import os

import streamlit as st
from groq import Groq
from pypdf import PdfReader

st.set_page_config(page_title="Resume Assistant", page_icon="📄", layout="wide")

# ---------- Styling ----------
st.markdown(
    """
<style>
.block-container {padding-top: 2rem; max-width: 1100px;}
.hero {
    padding: 2.2rem 2rem; border-radius: 22px; margin-bottom: 1.5rem;
    background: linear-gradient(120deg, #0f766e 0%, #4f46e5 60%, #9333ea 100%);
    box-shadow: 0 12px 40px rgba(79, 70, 229, .35);
}
.hero h1 {margin: 0; font-size: 2.3rem; color: #fff;}
.hero p {margin: .4rem 0 0; color: #e0e7ff; font-size: 1.05rem;}
.stTabs [data-baseweb="tab-list"] {gap: 8px;}
.stTabs [data-baseweb="tab"] {border-radius: 12px; padding: 10px 18px;}
.stTabs [data-baseweb="tab-highlight"] {background-color: #14b8a6;}
.stButton > button {
    width: 100%; border: 0; border-radius: 12px; padding: .7rem 1rem; font-weight: 600;
    background: linear-gradient(90deg, #14b8a6, #6366f1); color: white;
}
.stButton > button:hover {filter: brightness(1.12); color: white;}
</style>
<div class="hero">
  <h1>📄 Resume Assistant</h1>
  <p>Get your resume reviewed, rewritten and matched to a job in seconds.</p>
</div>
""",
    unsafe_allow_html=True,
)

# ---------- Helpers ----------
def get_api_key(typed: str) -> str:
    if typed:
        return typed
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return os.getenv("GROQ_API_KEY", "")


FALLBACK_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "llama-3.1-8b-instant"]
SKIP = ("whisper", "tts", "guard", "embed", "compound", "orpheus", "playai")


@st.cache_data(ttl=3600, show_spinner=False)
def load_models(key: str):
    try:
        ids = [m.id for m in Groq(api_key=key).models.list().data]
        ids = sorted(i for i in ids if not any(x in i.lower() for x in SKIP))
        return ids or FALLBACK_MODELS
    except Exception:
        return FALLBACK_MODELS


def read_resume(file) -> str:
    if file.name.lower().endswith(".pdf"):
        reader = PdfReader(file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return file.read().decode("utf-8", errors="ignore")


def stream_answer(client, model, system, user):
    stream = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.5,
        stream=True,
    )
    for chunk in stream:
        yield chunk.choices[0].delta.content or ""


def run(task_system, task_user):
    if not api_key:
        st.error("Add your Groq API key in the sidebar to continue.")
        return
    if len(resume_text.strip()) < 50:
        st.error("Upload or paste your resume first (at least a few lines).")
        return
    client = Groq(api_key=api_key)
    with st.container(border=True):
        try:
            st.write_stream(stream_answer(client, model, task_system, task_user))
        except Exception as e:
            st.error(f"Groq request failed: {e}")


# ---------- Sidebar ----------
with st.sidebar:
    st.header("Settings")
    typed_key = st.text_input("Groq API key", type="password", placeholder="gsk_...")
    api_key = get_api_key(typed_key)
    models = load_models(api_key) if api_key else FALLBACK_MODELS
    model = st.selectbox("Model", models)
    st.caption("Get a free key at console.groq.com")
    st.divider()
    st.subheader("Your resume")
    up = st.file_uploader("Upload PDF or TXT", type=["pdf", "txt"])
    pasted = st.text_area("Or paste it here", height=180)

resume_text = read_resume(up) if up else pasted
if resume_text.strip():
    st.sidebar.success(f"Resume loaded ({len(resume_text.split())} words)")

SYS = "You are an expert career coach and recruiter. Be specific, honest and concise. Use markdown."

# ---------- Tabs ----------
t1, t2, t3, t4 = st.tabs(["📊 Review", "✨ Improve", "🎯 Job match", "✉️ Cover letter"])

with t1:
    st.subheader("Full resume review")
    st.write("Get a score out of 100, strengths, weaknesses and fixes.")
    if st.button("Review my resume", key="b1"):
        run(
            SYS,
            f"Review this resume. Give: 1) an overall score /100, 2) top strengths, "
            f"3) weaknesses, 4) missing keywords, 5) five concrete fixes.\n\nRESUME:\n{resume_text}",
        )

with t2:
    st.subheader("Rewrite for impact")
    tone = st.radio("Tone", ["Professional", "Confident", "Creative"], horizontal=True)
    if st.button("Improve my resume", key="b2"):
        run(
            SYS,
            f"Rewrite the weak parts of this resume in a {tone.lower()} tone. Use strong action verbs "
            f"and measurable results. Show each as Before / After.\n\nRESUME:\n{resume_text}",
        )

with t3:
    st.subheader("Match with a job")
    jd = st.text_area("Paste the job description", height=180, key="jd")
    if st.button("Check my match", key="b3"):
        if len(jd.strip()) < 30:
            st.error("Paste the job description first.")
        else:
            run(
                SYS,
                f"Compare the resume with the job description. Give a match percentage, matching skills, "
                f"missing skills, and exact edits to raise the match.\n\nRESUME:\n{resume_text}\n\nJOB:\n{jd}",
            )

with t4:
    st.subheader("Cover letter writer")
    role = st.text_input("Role and company", placeholder="Python Developer at Acme")
    if st.button("Write cover letter", key="b4"):
        if not role.strip():
            st.error("Enter the role and company.")
        else:
            run(
                SYS,
                f"Write a one-page cover letter for: {role}. Base it only on this resume.\n\nRESUME:\n{resume_text}",
            )
