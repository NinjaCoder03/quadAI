import os
import streamlit as st
from PIL import Image
from pydantic import BaseModel, Field
from typing import Literal, List
from google import genai
from google.genai import types

# --- Page Config ---
st.set_page_config(
    page_title="quadAI",
    page_icon="✦",
    layout="centered",
)

# --- Clean Google-Style Dark UI ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .stApp {
        background-color: #131314;
        color: #e3e3e3;
    }
    .block-container {
        max-width: 760px;
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }

    /* Header */
    .brand-title {
        font-size: 2.1rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #ffffff;
        margin-bottom: 0.25rem;
    }
    .sparkle {
        background: linear-gradient(135deg, #4285f4, #9b72cb, #d96570);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .brand-sub {
        font-size: 1rem;
        color: #bdc1c6;
        margin-bottom: 1.6rem;
    }

    /* High-Contrast Widget Labels */
    .stTextArea label p,
    .stFileUploader label p {
        color: #f1f3f4 !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        margin-bottom: 0.35rem !important;
    }

    /* Text Area */
    .stTextArea textarea {
        background-color: #1e1f20 !important;
        color: #f1f3f4 !important;
        border: 1px solid #3c4043 !important;
        border-radius: 14px !important;
        font-size: 0.98rem !important;
        padding: 0.9rem !important;
    }
    .stTextArea textarea:focus {
        border-color: #8ab4f8 !important;
        box-shadow: 0 0 0 1px #8ab4f8 !important;
    }

    /* Dark-Matched File Uploader Dropzones */
    [data-testid="stFileUploaderDropzone"] {
        background-color: #1e1f20 !important;
        border: 1.5px dashed #5f6368 !important;
        border-radius: 14px !important;
        padding: 1rem !important;
        color: #e3e3e3 !important;
        transition: border-color 0.2s ease, background-color 0.2s ease;
    }
    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: #8ab4f8 !important;
        background-color: #252729 !important;
    }
    [data-testid="stFileUploaderDropzoneInstructions"] div,
    [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-testid="stFileUploaderDropzoneInstructions"] small {
        color: #bdc1c6 !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background-color: #282a2c !important;
        color: #a8c7fa !important;
        border: 1px solid #3c4043 !important;
        border-radius: 999px !important;
        font-weight: 600 !important;
    }
    [data-testid="stFileUploaderDropzone"] button:hover {
        background-color: #333537 !important;
        border-color: #8ab4f8 !important;
    }

    /* Buttons */
    div.stButton > button[kind="primary"] {
        background-color: #a8c7fa !important;
        color: #062e6f !important;
        border: none !important;
        border-radius: 999px !important;
        padding: 0.65rem 1.5rem !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        margin-top: 0.4rem !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #d3e3fd !important;
        color: #041e49 !important;
    }
    div.stButton > button[kind="secondary"] {
        background-color: #1e1f20 !important;
        color: #e3e3e3 !important;
        border: 1px solid #3c4043 !important;
        border-radius: 999px !important;
        font-size: 0.82rem !important;
        padding: 0.4rem 0.8rem !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        border-color: #8ab4f8 !important;
        background-color: #282a2c !important;
    }

    /* Verdict Banners */
    .card-high {
        background-color: #2c1618;
        border: 1px solid #f28b82;
        border-left: 6px solid #f28b82;
        border-radius: 14px;
        padding: 1.3rem;
        margin: 1.2rem 0;
    }
    .card-suspicious {
        background-color: #2b2111;
        border: 1px solid #fdd663;
        border-left: 6px solid #fdd663;
        border-radius: 14px;
        padding: 1.3rem;
        margin: 1.2rem 0;
    }
    .card-safe {
        background-color: #13281e;
        border: 1px solid #81c995;
        border-left: 6px solid #81c995;
        border-radius: 14px;
        padding: 1.3rem;
        margin: 1.2rem 0;
    }
    .info-box {
        background-color: #1e1f20;
        border: 1px solid #333537;
        border-radius: 12px;
        padding: 1rem 1.1rem;
        margin-bottom: 0.8rem;
        font-size: 0.94rem;
        color: #e3e3e3;
    }
    .helpline-box {
        background-color: rgba(138, 180, 248, 0.12);
        border: 1px solid rgba(138, 180, 248, 0.35);
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        color: #d2e3fc;
        font-size: 0.9rem;
        margin-top: 0.8rem;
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
    scam_category: str = Field(
        description="Short label like 'Digital Arrest Impersonation', 'Fake Bank KYC', 'Courier Customs Scam', 'Task/Job Phishing', or 'Legitimate Message'."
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

# --- Demo Presets ---
SAMPLES = {
    "🚨 Digital Arrest": (
        "URGENT NOTICE FROM MUMBAI CYBER CRIME & FEDEX: A parcel booked with your Aadhaar card "
        "containing illegal drugs and 5 passports was seized at customs. Your bank accounts will be "
        "frozen in 2 hours under a Digital Arrest warrant. Join Skype video verification immediately "
        "with Inspector Sharma or face arrest."
    ),
    "⚠️ Fake Bank KYC": (
        "Dear Customer, Your SBI YONO account will be BLOCKED today due to incomplete PAN KYC. "
        "Update immediately at http://sbi-kyc-update-alert.in/verify to avoid account freeze."
    ),
    "🎓 Job / Task Scam": (
        "Hi! We saw your resume. Earn ₹3,500–₹8,000 daily from home by liking YouTube videos and "
        "completing prepaid merchant tasks. Join our Telegram HR group now to claim your ₹500 welcome bonus!"
    ),
    "✅ Safe Alert": (
        "Your A/C XX4821 is debited by Rs.450.00 on 05-Dec-26 via UPI Ref 634019284712. "
        "If not done by you, call 1800-11-2211 or report on your official bank app. Never share OTP."
    ),
}

# --- Clean Header ---
st.markdown('<div class="brand-title"><span class="sparkle">✦</span> quadAI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="brand-sub">Check any suspicious message, link, screenshot, or call recording before you share OTPs or money.</div>',
    unsafe_allow_html=True,
)

# --- Quick Demo Pills ---
if "user_input" not in st.session_state:
    st.session_state.user_input = ""

st.markdown('<div style="color:#bdc1c6; font-size:0.88rem; margin-bottom:0.4rem;">Try an example:</div>', unsafe_allow_html=True)
p_cols = st.columns(4)
for idx, (label, text) in enumerate(SAMPLES.items()):
    with p_cols[idx]:
        if st.button(label, key=f"sample_{idx}", use_container_width=True):
            st.session_state.user_input = text
            st.rerun()

# --- Main Inputs ---
user_text = st.text_area(
    "Paste message, link, or what the caller said:",
    value=st.session_state.user_input,
    height=130,
    placeholder="Paste a suspicious WhatsApp message, SMS, link, or call script here...",
)

col_u1, col_u2 = st.columns(2)
with col_u1:
    uploaded_image = st.file_uploader("📸 Upload Screenshot (optional)", type=["png", "jpg", "jpeg", "webp"])
with col_u2:
    uploaded_audio = st.file_uploader("🎙️ Upload Call Recording (optional)", type=["mp3", "wav", "m4a", "ogg"])

image_obj = None
if uploaded_image is not None:
    image_obj = Image.open(uploaded_image)
    st.image(image_obj, caption="Uploaded screenshot", width=280)

if uploaded_audio is not None:
    st.audio(uploaded_audio)

# --- Primary Action Button ---
if st.button("✦ Check for Scam", type="primary", use_container_width=True):
    if not user_text.strip() and image_obj is None and uploaded_audio is None:
        st.warning("Please paste a message/link or upload a screenshot or call recording first.")
        st.stop()

    client = get_client()
    if client is None:
        st.error("GEMINI_API_KEY is missing in Streamlit Cloud Secrets.")
        st.stop()

    with st.spinner("Checking for scam signs..."):
        try:
            system_instruction = (
                "You are quadAI, a protective digital safety assistant for elderly parents, students, "
                "and non-tech-savvy users. Analyze the message, link, call audio, or screenshot at the "
                "initial contact stage before any money or data is lost. Detect impersonation (police, CBI, "
                "customs, banks, couriers, relatives), fake domains, urgency/fear tactics, and job scams. "
                "Respond in warm, crystal-clear, jargon-free English."
            )

            contents = []
            if image_obj is not None:
                contents.append(image_obj)
            if uploaded_audio is not None:
                mime_type = uploaded_audio.type or "audio/mp3"
                contents.append(types.Part.from_bytes(data=uploaded_audio.getvalue(), mime_type=mime_type))
            contents.append(user_text.strip() if user_text.strip() else "Analyze this screenshot or audio for scam signs.")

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

            result = ScamAnalysis.model_validate_json(response.text)

            # --- Result Banner ---
            if result.risk_level == "High Risk":
                st.markdown(
                    f'<div class="card-high"><h3 style="margin:0 0 0.4rem 0; color:#f28b82;">🚨 HIGH RISK SCAM — STOP!</h3>'
                    f'<strong>{result.scam_category}</strong><br><br>{result.plain_summary}</div>',
                    unsafe_allow_html=True,
                )
            elif result.risk_level == "Suspicious":
                st.markdown(
                    f'<div class="card-suspicious"><h3 style="margin:0 0 0.4rem 0; color:#fdd663;">⚠️ SUSPICIOUS — BE CAREFUL</h3>'
                    f'<strong>{result.scam_category}</strong><br><br>{result.plain_summary}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="card-safe"><h3 style="margin:0 0 0.4rem 0; color:#81c995;">✅ LIKELY SAFE</h3>'
                    f'<strong>{result.scam_category}</strong><br><br>{result.plain_summary}</div>',
                    unsafe_allow_html=True,
                )

            # --- Warning Signs & What To Do ---
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### 🚩 Warning Signs")
                for flag in result.red_flags:
                    st.markdown(f'<div class="info-box">• {flag}</div>', unsafe_allow_html=True)

            with c2:
                st.markdown("#### 🛡️ What To Do Now")
                for idx, step in enumerate(result.action_steps, 1):
                    st.markdown(f'<div class="info-box"><strong>{idx}.</strong> {step}</div>', unsafe_allow_html=True)

            # --- Helpline & Family Alert ---
            if result.risk_level in ["High Risk", "Suspicious"]:
                st.markdown(
                    '<div class="helpline-box">📞 <strong>Need Help?</strong> Call India\'s Cyber Crime Helpline at '
                    '<strong>1930</strong> or visit <strong>cybercrime.gov.in</strong>. Never share OTPs or PINs.</div>',
                    unsafe_allow_html=True,
                )

            st.markdown("#### 👨‍👩‍👧 Share with Family to Double-Check")
            st.code(result.family_alert_text, language=None)

        except Exception as e:
            st.error(f"Could not complete check: {e}")
