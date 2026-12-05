import os
import streamlit as st
from PIL import Image
from pydantic import BaseModel, Field
from typing import Literal, List
from google import genai
from google.genai import types

# --- Page Config ---
st.set_page_config(
    page_title="quadAI — Real-Time Scam & Fraud Shield",
    page_icon="🛡️",
    layout="centered",
)

# --- Custom Accessible UI Styling ---
st.markdown("""
<style>
    .big-title { font-size: 2.3rem; font-weight: 800; margin-bottom: 0.2rem; }
    .subtitle { font-size: 1.1rem; color: #555; margin-bottom: 1.5rem; }
    .banner-high {
        background-color: #ffe6e6; border-left: 8px solid #d90429;
        padding: 1.2rem; border-radius: 10px; color: #59000f; margin: 1rem 0;
    }
    .banner-suspicious {
        background-color: #fff4e0; border-left: 8px solid #f77f00;
        padding: 1.2rem; border-radius: 10px; color: #5c2d00; margin: 1rem 0;
    }
    .banner-safe {
        background-color: #e6f9ed; border-left: 8px solid #2b9348;
        padding: 1.2rem; border-radius: 10px; color: #0b3d1e; margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# --- Structured Output Schema ---
class ScamAnalysis(BaseModel):
    risk_level: Literal["Safe", "Suspicious", "High Risk"] = Field(
        description="Overall risk classification of the message, call transcript, link, or screenshot."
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

# --- API Client Loader (Reads securely from Streamlit Cloud Secrets) ---
def get_client():
    api_key = st.secrets.get("GEMINI_API_KEY") if "GEMINI_API_KEY" in st.secrets else os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

# --- Sample Presets for Live Demo & Testing ---
SAMPLES = {
    "Select a sample scam to test...": "",
    "🚨 Digital Arrest / Police Impersonation": (
        "URGENT NOTICE FROM MUMBAI CYBER CRIME & FEDEX: A parcel booked with your Aadhaar card "
        "containing illegal drugs and 5 passports was seized at customs. Your bank accounts will be "
        "frozen in 2 hours under a Digital Arrest warrant. Join Skype video verification immediately "
        "with Inspector Sharma or face arrest."
    ),
    "⚠️ Fake Bank KYC Suspension SMS": (
        "Dear Customer, Your SBI YONO account will be BLOCKED today due to incomplete PAN KYC. "
        "Update immediately at http://sbi-kyc-update-alert.in/verify to avoid account freeze."
    ),
    "🎓 Student Internship / Task Scam": (
        "Hi! We saw your resume. Earn ₹3,500–₹8,000 daily from home by liking YouTube videos and "
        "completing prepaid merchant tasks. Join our Telegram HR group now to claim your ₹500 welcome bonus!"
    ),
    "✅ Safe Bank Alert (Control Test)": (
        "Your A/C XX4821 is debited by Rs.450.00 on 05-Dec-26 via UPI Ref 634019284712. "
        "If not done by you, call 1800-11-2211 or report on your official bank app. Never share OTP."
    ),
}

# --- Header ---
st.markdown('<div class="big-title">🛡️ quadAI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Real-time scam & impersonation shield — check any suspicious SMS, call script, link, or screenshot before you lose money or data.</div>',
    unsafe_allow_html=True,
)

# --- Input Section ---
if "message_input" not in st.session_state:
    st.session_state.message_input = ""

selected_sample = st.selectbox("🧪 Try a real-world scam example (for instant testing):", list(SAMPLES.keys()))
if selected_sample != "Select a sample scam to test...":
    st.session_state.message_input = SAMPLES[selected_sample]

user_text = st.text_area(
    "1️⃣ Paste the suspicious SMS, WhatsApp message, email, link, or what the caller said:",
    value=st.session_state.message_input,
    height=135,
    placeholder="Example: 'Your electricity will be cut tonight at 9 PM. Call this number immediately...'",
)

uploaded_file = st.file_uploader(
    "2️⃣ Optional: Upload a screenshot (WhatsApp chat, SMS, fake payment screen, or caller ID):",
    type=["png", "jpg", "jpeg", "webp"],
)

image_obj = None
if uploaded_file is not None:
    image_obj = Image.open(uploaded_file)
    st.image(image_obj, caption="Uploaded screenshot ready for quadAI check", width=300)

# --- Analyze Button ---
if st.button("🔍 Analyze with quadAI", type="primary", use_container_width=True):
    if not user_text.strip() and image_obj is None:
        st.warning("Please paste a message/link or upload a screenshot first.")
        st.stop()

    client = get_client()
    if client is None:
        st.error("GEMINI_API_KEY is missing. Add it in Streamlit Cloud Secrets (GEMINI_API_KEY = \"...\").")
        st.stop()

    with st.spinner("quadAI is checking sender patterns, urgency tricks, and links..."):
        try:
            system_instruction = (
                "You are quadAI, a protective digital safety assistant built for elderly parents, "
                "students, and non-tech-savvy users. Analyze the user's message, link, call transcript, or "
                "screenshot at 'The Approach' stage before any money or data is lost. "
                "Detect impersonation (police, CBI, customs, banks, couriers, relatives), fake domains, "
                "urgency/fear tactics, and task/job scams. Write in warm, crystal-clear, jargon-free English."
            )

            contents = []
            if image_obj is not None:
                contents.append(image_obj)
            prompt_text = user_text.strip() if user_text.strip() else "Analyze this uploaded screenshot for potential scam signs."
            contents.append(prompt_text)

            response = client.models.generate_content(
               model="gemini-3.5-flash-lite",
```[span_3](start_span)[span_3](end_span)
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_schema=ScamAnalysis,
                    temperature=0.2,
                ),
            )

            result = ScamAnalysis.model_validate_json(response.text)

            # --- Render Result Banner ---
            if result.risk_level == "High Risk":
                st.markdown(
                    f'<div class="banner-high"><h2>🚨 HIGH RISK SCAM DETECTED — STOP!</h2>'
                    f'<strong>Type:</strong> {result.scam_category}<br><br>{result.plain_summary}</div>',
                    unsafe_allow_html=True,
                )
            elif result.risk_level == "Suspicious":
                st.markdown(
                    f'<div class="banner-suspicious"><h2>⚠️ SUSPICIOUS — DO NOT TRUST YET</h2>'
                    f'<strong>Type:</strong> {result.scam_category}<br><br>{result.plain_summary}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="banner-safe"><h2>✅ LIKELY SAFE</h2>'
                    f'<strong>Type:</strong> {result.scam_category}<br><br>{result.plain_summary}</div>',
                    unsafe_allow_html=True,
                )

            # --- Two Columns: Red Flags & Next Steps ---
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 🚩 Warning Signs Spotted")
                for flag in result.red_flags:
                    st.markdown(f"- {flag}")

            with col2:
                st.markdown("### 🛡️ What To Do Right Now")
                for idx, step in enumerate(result.action_steps, 1):
                    st.markdown(f"*{idx}.* {step}")

            # --- Family Safety Check ---
            st.markdown("---")
            st.markdown("### 👨‍👩‍👧 Ask a Family Member Before Acting")
            st.caption("Copy and send this message on WhatsApp to double-check with someone you trust:")
            st.code(result.family_alert_text, language=None)

        except Exception as e:
            st.error(f"Analysis failed: {e}")
