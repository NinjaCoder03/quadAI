import os
import time
import streamlit as st
from PIL import Image
from pydantic import BaseModel, Field
from typing import Literal, List
from google import genai
from google.genai import types

# --- Page Config ---
st.set_page_config(
    page_title="quadAI • Google AI Studio Edition",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- Google AI Studio Authentic Dark Theme CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Roboto+Mono:wght@400;500;700&display=swap');

    /* Google AI Studio Core Surface Palette */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .stApp {
        background-color: #131314;
        color: #e3e3e3;
    }
    .block-container {
        max-width: 1360px;
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
    }

    /* Top AI Studio Toolbar */
    .studio-topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background-color: #1e1f20;
        border: 1px solid #333537;
        border-radius: 12px;
        padding: 0.7rem 1.2rem;
        margin-bottom: 1.2rem;
    }
    .studio-brand {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        font-size: 1.15rem;
        font-weight: 600;
        color: #e3e3e3;
    }
    .sparkle-badge {
        background: linear-gradient(135deg, #4285f4, #9b72cb, #d96570);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 1.35rem;
        font-weight: 700;
    }
    .studio-breadcrumb {
        font-size: 0.82rem;
        color: #9aa0a6;
        background-color: #282a2c;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        border: 1px solid #3c4043;
    }
    .studio-status {
        font-family: 'Roboto Mono', monospace;
        font-size: 0.76rem;
        color: #8ab4f8;
        background-color: rgba(138, 180, 248, 0.1);
        border: 1px solid rgba(138, 180, 248, 0.3);
        padding: 0.28rem 0.75rem;
        border-radius: 999px;
    }

    /* AI Studio Card Surfaces */
    .studio-panel {
        background-color: #1e1f20;
        border: 1px solid #333537;
        border-radius: 16px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }
    .panel-header {
        font-size: 0.76rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #9aa0a6;
        margin-bottom: 0.75rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    /* Input Boxes styled like AI Studio Prompt Box */
    .stTextArea textarea {
        background-color: #1e1f20 !important;
        color: #e3e3e3 !important;
        border: 1px solid #3c4043 !important;
        border-radius: 14px !important;
        font-size: 0.96rem !important;
        padding: 0.9rem !important;
    }
    .stTextArea textarea:focus {
        border-color: #8ab4f8 !important;
        box-shadow: 0 0 0 1px #8ab4f8 !important;
    }

    /* Pill Buttons & Run CTA (Google Blue #8ab4f8 / #a8c7fa) */
    div.stButton > button[kind="primary"] {
        background-color: #a8c7fa !important;
        color: #062e6f !important;
        border: none !important;
        border-radius: 999px !important;
        padding: 0.55rem 1.4rem !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        transition: background-color 0.15s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #d3e3fd !important;
        color: #041e49 !important;
    }
    div.stButton > button[kind="secondary"] {
        background-color: #282a2c !important;
        color: #e3e3e3 !important;
        border: 1px solid #3c4043 !important;
        border-radius: 10px !important;
        text-align: left !important;
        font-size: 0.85rem !important;
        padding: 0.55rem 0.85rem !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        background-color: #333537 !important;
        border-color: #8ab4f8 !important;
    }

    /* Response Cards */
    .result-high {
        background-color: #2c1618;
        border: 1px solid #f28b82;
        border-left: 5px solid #f28b82;
        border-radius: 14px;
        padding: 1.25rem;
        margin-bottom: 1rem;
    }
    .result-suspicious {
        background-color: #2b2111;
        border: 1px solid #fdd663;
        border-left: 5px solid #fdd663;
        border-radius: 14px;
        padding: 1.25rem;
        margin-bottom: 1rem;
    }
    .result-safe {
        background-color: #13281e;
        border: 1px solid #81c995;
        border-left: 5px solid #81c995;
        border-radius: 14px;
        padding: 1.25rem;
        margin-bottom: 1rem;
    }
    .chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-bottom: 0.7rem;
    }
    .studio-chip {
        font-family: 'Roboto Mono', monospace;
        font-size: 0.75rem;
        background-color: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.16);
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        color: #e3e3e3;
    }
    .bullet-card {
        background-color: #282a2c;
        border: 1px solid #3c4043;
        border-radius: 10px;
        padding: 0.75rem 0.95rem;
        margin-bottom: 0.55rem;
        font-size: 0.92rem;
        color: #e3e3e3;
    }
    .inspector-row {
        display: flex;
        justify-content: space-between;
        padding: 0.55rem 0;
        border-bottom: 1px solid #2c2e30;
        font-size: 0.84rem;
    }
    .inspector-key { color: #9aa0a6; }
    .inspector-val {
        font-family: 'Roboto Mono', monospace;
        color: #e3e3e3;
        font-weight: 500;
    }
    .helpline-strip {
        background-color: rgba(138, 180, 248, 0.12);
        border: 1px solid rgba(138, 180, 248, 0.35);
        border-radius: 12px;
        padding: 0.85rem 1rem;
        color: #d2e3fc;
        font-size: 0.88rem;
        margin-top: 0.9rem;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# --- Structured Output Schema ---
class ScamAnalysis(BaseModel):
    risk_level: Literal["Safe", "Suspicious", "High Risk"] = Field(
        description="Overall risk classification of the message, call audio, link, or screenshot."
    )
    risk_score: int = Field(
        description="Numerical threat score from 0 (completely safe) to 100 (confirmed critical scam)."
    )
    attack_vector: str = Field(
        description="Contact vector such as 'WhatsApp / Video Impersonation', 'Phishing SMS / Fake URL', 'Voice Call Social Engineering', or 'Verified Institutional Alert'."
    )
    scam_category: str = Field(
        description="Short label like 'Digital Arrest Impersonation', 'Fake Bank KYC', 'Courier Customs Scam', 'Task/Job Phishing', or 'Legitimate Communication'."
    )
    plain_summary: str = Field(
        description="One simple, calm sentence explaining what is happening in plain English for an elderly parent or student."
    )
    red_flags: List[str] = Field(
        description="3 short, concrete warning signs spotted in the input (or positive trust signals if Safe)."
    )
    action_steps: List[str] = Field(
        description="3 immediate, step-by-step instructions telling the user exactly what to do or NOT do right now."
    )
    family_alert_text: str = Field(
        description="A short, ready-to-forward WhatsApp message the user can send to a family member to double-check."
    )

# --- API Client Loader ---
def get_client():
    api_key = st.secrets.get("GEMINI_API_KEY") if "GEMINI_API_KEY" in st.secrets else os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

# --- Preset Prompts ---
PRESETS = {
    "🚨 Digital Arrest / CBI Impersonation": (
        "URGENT NOTICE FROM MUMBAI CYBER CRIME & FEDEX: A parcel booked with your Aadhaar card "
        "containing illegal drugs and 5 passports was seized at customs. Your bank accounts will be "
        "frozen in 2 hours under a Digital Arrest warrant. Join Skype video verification immediately "
        "with Inspector Sharma or face arrest."
    ),
    "⚠️ Fake SBI KYC Suspension SMS": (
        "Dear Customer, Your SBI YONO account will be BLOCKED today due to incomplete PAN KYC. "
        "Update immediately at http://sbi-kyc-update-alert.in/verify to avoid account freeze."
    ),
    "🎓 Student Internship / Task Scam": (
        "Hi! We saw your resume. Earn ₹3,500–₹8,000 daily from home by liking YouTube videos and "
        "completing prepaid merchant tasks. Join our Telegram HR group now to claim your ₹500 welcome bonus!"
    ),
    "✅ Legitimate Bank Alert (Control)": (
        "Your A/C XX4821 is debited by Rs.450.00 on 05-Dec-26 via UPI Ref 634019284712. "
        "If not done by you, call 1800-11-2211 or report on your official bank app. Never share OTP."
    ),
}

# --- Top Google AI Studio Header Bar ---
st.markdown("""
<div class="studio-topbar">
    <div class="studio-brand">
        <span class="sparkle-badge">✦</span>
        <span>quadAI</span>
        <span class="studio-breadcrumb">PromptWars X Quad Bengaluru • Stage 01: The Approach</span>
    </div>
    <div class="studio-status">✦ gemini-3.5-flash-lite • Ready</div>
</div>
""", unsafe_allow_html=True)

# --- 3-Pane AI Studio Layout: Left Nav | Center Workspace | Right Run Settings ---
nav_col, main_col, settings_col = st.columns([0.9, 2.1, 0.95], gap="medium")

if "prompt_text" not in st.session_state:
    st.session_state.prompt_text = ""

# --- PANE 1: Left Prompt Library ---
with nav_col:
    st.markdown('<div class="panel-header"><span>Prompt Gallery</span><span>4</span></div>', unsafe_allow_html=True)
    for label, sample_body in PRESETS.items():
        if st.button(label, key=f"preset_{label}", use_container_width=True):
            st.session_state.prompt_text = sample_body
            st.rerun()

    if st.button("🧹 Clear Workspace", key="clear_btn", use_container_width=True):
        st.session_state.prompt_text = ""
        st.rerun()

    st.markdown("""
    <div class="studio-panel" style="margin-top: 1rem;">
        <div class="panel-header"><span>System Instruction</span></div>
        <div style="font-size: 0.8rem; color: #9aa0a6; line-height: 1.5;">
            Protective AI agent tuned for elderly parents, students & non-tech-savvy users to flag initial scam contact before OTP or fund loss.
        </div>
    </div>
    """, unsafe_allow_html=True)

# --- PANE 2: Center Interactive Prompt & Response Canvas ---
with main_col:
    st.markdown('<div class="panel-header"><span>Multimodal Threat Workspace</span><span>Text • Image • Audio</span></div>', unsafe_allow_html=True)

    user_text = st.text_area(
        "Input Prompt",
        value=st.session_state.prompt_text,
        height=135,
        label_visibility="collapsed",
        placeholder="Paste suspicious WhatsApp message, SMS, fake link, or call transcript—or select a preset on the left...",
    )

    m_col1, m_col2 = st.columns(2)
    with m_col1:
        uploaded_image = st.file_uploader("Attach Screenshot", type=["png", "jpg", "jpeg", "webp"])
    with m_col2:
        uploaded_audio = st.file_uploader("Attach Call Audio", type=["mp3", "wav", "m4a", "ogg"])

    image_obj = None
    if uploaded_image is not None:
        image_obj = Image.open(uploaded_image)
        st.image(image_obj, caption="Attached Visual Input", width=260)

    if uploaded_audio is not None:
        st.audio(uploaded_audio)

    run_col1, run_col2 = st.columns([1, 2.5])
    with run_col1:
        run_clicked = st.button("▶️ Run", type="primary", use_container_width=True)
    with run_col2:
        st.markdown(
            '<div style="padding-top: 0.55rem; font-size: 0.82rem; color: #9aa0a6;">'
            'Structured JSON Output • Real-time Scam & Impersonation Guardrail</div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")

    if not run_clicked:
        st.markdown("""
        <div class="studio-panel" style="text-align: center; padding: 2.2rem 1.2rem;">
            <div style="font-size: 1.4rem; margin-bottom: 0.4rem;">✦</div>
            <div style="font-size: 1rem; font-weight: 600; color: #e3e3e3; margin-bottom: 0.35rem;">
                Start inspecting suspicious contact
            </div>
            <div style="font-size: 0.86rem; color: #9aa0a6; max-width: 480px; margin: 0 auto;">
                Pick a sample scenario from the left panel or paste your own message, screenshot, or call audio above and click <strong>▶️ Run</strong>.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        if not user_text.strip() and image_obj is None and uploaded_audio is None:
            st.warning("Enter text or attach a screenshot/audio clip before clicking ▶️ Run.")
            st.stop()

        client = get_client()
        if client is None:
            st.error("GEMINI_API_KEY missing in Streamlit Cloud Secrets.")
            st.stop()

        t0 = time.time()
        with st.spinner("Running Gemini 3.5 Flash-Lite safety evaluation..."):
            try:
                system_instruction = (
                    "You are quadAI, a protective digital safety assistant built for elderly parents, "
                    "students, and non-tech-savvy users. Analyze the user's message, link, call audio, or "
                    "screenshot at 'The Approach' stage before any money or data is lost. "
                    "Detect impersonation (police, CBI, customs, banks, couriers, relatives), fake domains, "
                    "urgency/fear tactics, and task/job scams. Write in warm, crystal-clear, jargon-free English."
                )

                contents = []
                if image_obj is not None:
                    contents.append(image_obj)
                if uploaded_audio is not None:
                    mime_type = uploaded_audio.type or "audio/mp3"
                    contents.append(
                        types.Part.from_bytes(
                            data=uploaded_audio.getvalue(),
                            mime_type=mime_type,
                        )
                    )
                prompt_text = (
                    user_text.strip()
                    if user_text.strip()
                    else "Analyze the uploaded screenshot or call audio for potential scam signs."
                )
                contents.append(prompt_text)

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_schema=ScamAnalysis,
                        temperature=0.2,
                    ),
                )

                latency = round(time.time() - t0, 2)
                st.session_state["last_latency"] = f"{latency}s"
                result = ScamAnalysis.model_validate_json(response.text)
                st.session_state["last_score"] = f"{result.risk_score}/100"

                if result.risk_level == "High Risk":
                    box_cls, badge_icon = "result-high", "🚨"
                elif result.risk_level == "Suspicious":
                    box_cls, badge_icon = "result-suspicious", "⚠️"
                else:
                    box_cls, badge_icon = "result-safe", "✅"

                st.markdown(f"""
                <div class="{box_cls}">
                    <div class="chip-row">
                        <span class="studio-chip">{badge_icon} {result.risk_level.upper()}</span>
                        <span class="studio-chip">THREAT SCORE: {result.risk_score}/100</span>
                        <span class="studio-chip">{result.attack_vector}</span>
                    </div>
                    <div style="font-size: 1.2rem; font-weight: 700; color: #ffffff; margin-bottom: 0.35rem;">
                        {result.scam_category}
                    </div>
                    <div style="font-size: 0.96rem; color: #e3e3e3; line-height: 1.55;">
                        {result.plain_summary}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                out_t1, out_t2, out_t3 = st.tabs(["🚩 Red Flags", "🛡️ Action Steps", "👨‍👩‍👧 Family Alert"])
                with out_t1:
                    for flag in result.red_flags:
                        st.markdown(f'<div class="bullet-card">• {flag}</div>', unsafe_allow_html=True)
                with out_t2:
                    for i, step in enumerate(result.action_steps, 1):
                        st.markdown(f'<div class="bullet-card"><strong>{i}.</strong> {step}</div>', unsafe_allow_html=True)
                with out_t3:
                    st.caption("Copy & forward on WhatsApp to double-check with family:")
                    st.code(result.family_alert_text, language=None)

                if result.risk_level in ["High Risk", "Suspicious"]:
                    st.markdown("""
                    <div class="helpline-strip">
                        📞 <strong>Emergency Helpline:</strong> Call India's National Cyber Crime Helpline at
                        <strong>1930</strong> or report at <strong>cybercrime.gov.in</strong>. Never share OTPs or UPI PINs.
                    </div>
                    """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Run failed: {e}")

# --- PANE 3: Right Model & Run Settings Inspector ---
with settings_col:
    last_lat = st.session_state.get("last_latency", "—")
    last_sc = st.session_state.get("last_score", "—")
    st.markdown(f"""
    <div class="studio-panel">
        <div class="panel-header"><span>Run Settings</span><span>API</span></div>
        <div class="inspector-row">
            <span class="inspector-key">Model</span>
            <span class="inspector-val">gemini-3.5-flash-lite</span>
        </div>
        <div class="inspector-row">
            <span class="inspector-key">Temperature</span>
            <span class="inspector-val">0.2</span>
        </div>
        <div class="inspector-row">
            <span class="inspector-key">Output Format</span>
            <span class="inspector-val">application/json</span>
        </div>
        <div class="inspector-row">
            <span class="inspector-key">Modalities</span>
            <span class="inspector-val">Text / Vision / Audio</span>
        </div>
        <div class="inspector-row">
            <span class="inspector-key">Last Latency</span>
            <span class="inspector-val">{last_lat}</span>
        </div>
        <div class="inspector-row" style="border-bottom: none;">
            <span class="inspector-key">Threat Index</span>
            <span class="inspector-val">{last_sc}</span>
        </div>
    </div>
    <div class="studio-panel">
        <div class="panel-header"><span>Protection Scope</span></div>
        <div style="font-size: 0.8rem; color: #9aa0a6; line-height: 1.55;">
            • Digital Arrest & Police Spoofing<br>
            • Fake Bank KYC & UPI Links<br>
            • Courier / Customs Extortion<br>
            • Student Job & Task Scams
        </div>
    </div>
    """, unsafe_allow_html=True)
