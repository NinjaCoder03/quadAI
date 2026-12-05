# 🛡️ quadAI — Real-Time Scam & Impersonation Shield

> *Built for PromptWars X Quad Bengaluru | Stage 01: The Approach*

*quadAI* is a lightweight, multimodal AI safety tool that helps elderly parents, students, and everyday users spot and stop scams at the initial contact stage ("The Approach")—before any OTP, personal data, or money is lost.

## 🔗 Live Demo
👉 *[Launch quadAI Live App](https://quadai-oakoauu4kecifxwzkaqici.streamlit.app/)*

---

## 🎯 The Problem
Fraudsters increasingly reach vulnerable victims through WhatsApp messages, SMS alerts, fake KYC links, phone calls, and video-call impersonations—posing as the police/CBI ("Digital Arrest"), banks, couriers, or employers. Non-tech-savvy users often panic under manufactured urgency and act before consulting family.

## 💡 How quadAI Solves It
quadAI acts as a calm, plain-English second opinion right at the moment a suspicious message, link, screenshot, or call arrives:
1. *Multimodal Inspection:* Users can paste suspicious SMS/WhatsApp text or links, upload a screenshot of a chat/payment screen, or upload a suspicious call recording (MP3/WAV).
2. *Structured AI Risk Triage:* Powered by Google's *gemini-3.5-flash-lite* with Pydantic structured outputs, quadAI evaluates authority impersonation, fake domains, and urgency traps to classify contact as *Safe, **Suspicious, or **High Risk*.
3. *Plain-English Guidance & Family Loop:* Displays a color-coded alert banner, 3 concrete warning signs, 3 immediate protective steps, a ready-to-forward *WhatsApp Family Alert* message, and direct emergency guidance to India's *1930* National Cyber Crime Helpline (cybercrime.gov.in).

---

## ✨ Key Features
- *Instant Risk Verdicts:* Clear *Safe / Suspicious / High Risk* classification designed for high readability.
- *Screenshot & Call Audio Analysis:* Native multimodal checks for WhatsApp/UPI screenshots and voice call clips alongside text and URLs.
- *1-Click Demo Presets:* Built-in test cases (Digital Arrest Impersonation, Fake Bank KYC SMS, Student Internship/Task Scam, and a Legitimate Bank Alert control test) for rapid verification.
- *Zero-Footprint Cloud Architecture:* Serverless deployment with encrypted API secret management and zero local database storage of user inputs.

---

## 🛠️ Tech Stack
- *Frontend & Cloud Hosting:* Streamlit Community Cloud
- *AI Engine:* Google GenAI SDK (google-genai) using gemini-3.5-flash-lite
- *Schema Validation & Media:* Pydantic (BaseModel), Pillow (PIL)
- *Version Control:* GitHub

---

## 🧪 Quick Start for Judges & Reviewers
1. Open *[quadAI](https://quadai-oakoauu4kecifxwzkaqici.streamlit.app/)*.
2. Choose any sample from *"🧪 Try a real-world scam example"* (or paste your own text / upload a screenshot or audio clip).
3. Click *"🔍 Analyze with quadAI"* to view the risk assessment, warning signs, action steps, and copyable family alert.
