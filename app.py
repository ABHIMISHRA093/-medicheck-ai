import streamlit as st
import requests
from itertools import combinations
from datetime import datetime
from google import genai

# 1. Page Configuration
st.set_page_config(page_title="MediCheck AI Pro", page_icon="💊", layout="wide")

# 2. Modern Dark Cyber-Health CSS & Animations (High-Contrast Text Fixed)
st.markdown("""
<style>
    /* Main App Dark Navy Gradient Background */
    .stApp {
        background: radial-gradient(circle at top right, #0f2942 0%, #070d19 45%, #04070f 100%);
        color: #f1f5f9;
    }

    /* Top Streamlit Header Transparent */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Sidebar Dark Cyber Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #091224 0%, #050a14 100%) !important;
        border-right: 1px solid rgba(0, 245, 212, 0.25);
    }
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3, 
    [data-testid="stSidebar"] p, 
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {
        color: #e2e8f0 !important;
    }

    /* Sidebar Code Boxes (Quick Test Combos) Dark Background Fix */
    [data-testid="stSidebar"] pre, 
    [data-testid="stSidebar"] code,
    [data-testid="stCode"] {
        background-color: #0d1d36 !important;
        color: #00f5d4 !important;
        border: 1px solid rgba(0, 245, 212, 0.35) !important;
        border-radius: 8px !important;
    }

    /* Alert Boxes (Success, Warning, Error, Info) High Contrast Fix */
    [data-testid="stAlert"] {
        background-color: rgba(13, 27, 48, 0.92) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(0, 245, 212, 0.4) !important;
    }
    [data-testid="stAlert"] p, [data-testid="stAlert"] div {
        color: #f8fafc !important;
    }

    /* Top Container Spacing */
    .block-container {
        padding-top: 2rem;
    }

    /* Keyframe Animations */
    @keyframes neonGlow {
        0% { box-shadow: 0 0 12px rgba(0, 245, 212, 0.25), inset 0 0 10px rgba(0, 187, 249, 0.1); }
        50% { box-shadow: 0 0 25px rgba(0, 245, 212, 0.55), inset 0 0 18px rgba(0, 187, 249, 0.25); }
        100% { box-shadow: 0 0 12px rgba(0, 245, 212, 0.25), inset 0 0 10px rgba(0, 187, 249, 0.1); }
    }

    @keyframes floatIcon {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-6px); }
    }

    /* Glowing Cyber Header Banner */
    .cyber-banner {
        background: linear-gradient(135deg, rgba(13, 37, 63, 0.95) 0%, rgba(9, 64, 82, 0.9) 100%);
        border: 1px solid #00f5d4;
        padding: 26px 30px;
        border-radius: 16px;
        margin-top: 10px;
        margin-bottom: 24px;
        animation: neonGlow 4s infinite ease-in-out;
    }
    .cyber-banner h1 {
        color: #ffffff !important;
        margin: 0;
        font-size: 2.2rem;
        text-shadow: 0 0 12px rgba(0, 245, 212, 0.6);
    }
    .floating-pill {
        display: inline-block;
        animation: floatIcon 2.8s infinite ease-in-out;
    }
    .cyber-banner p {
        color: #94f7e8 !important;
        margin-top: 6px;
        font-size: 1.05rem;
    }

    /* Headings & Labels */
    h2, h3, label, .stMarkdown p {
        color: #f1f5f9 !important;
    }

    /* Input Box & Placeholder High Visibility */
    .stTextInput input {
        background-color: #0b162c !important;
        color: #ffffff !important;
        border: 1px solid rgba(0, 245, 212, 0.45) !important;
        border-radius: 10px !important;
    }
    .stTextInput input::placeholder {
        color: #94a3b8 !important;
        opacity: 1 !important;
    }
    .stTextInput input:focus {
        border-color: #00f5d4 !important;
        box-shadow: 0 0 12px rgba(0, 245, 212, 0.45) !important;
    }

    /* Glowing Neon Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #00bbf9 0%, #00f5d4 100%) !important;
        color: #040914 !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 800 !important;
        letter-spacing: 0.4px;
        transition: all 0.3s ease !important;
    }
    .stButton>button p {
        color: #040914 !important;
    }
    .stButton>button:hover {
        transform: translateY(-2px) scale(1.01);
        box-shadow: 0 0 20px rgba(0, 245, 212, 0.65) !important;
    }

    /* Download Button Styling */
    .stDownloadButton>button {
        background: rgba(0, 245, 212, 0.15) !important;
        color: #00f5d4 !important;
        border: 1px solid #00f5d4 !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
    }
    .stDownloadButton>button p {
        color: #00f5d4 !important;
    }
    .stDownloadButton>button:hover {
        background: #00f5d4 !important;
        box-shadow: 0 0 18px rgba(0, 245, 212, 0.6) !important;
    }
    .stDownloadButton>button:hover p {
        color: #040914 !important;
    }

    /* Neon Glass Metric Cards */
    [data-testid="stMetric"] {
        background: rgba(13, 27, 48, 0.85);
        border: 1px solid rgba(0, 187, 249, 0.45);
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.4);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        border-color: #00f5d4;
        box-shadow: 0 0 16px rgba(0, 245, 212, 0.35);
    }
    [data-testid="stMetricLabel"] p {
        color: #cbd5e1 !important;
    }
    [data-testid="stMetricValue"] {
        color: #00f5d4 !important;
        text-shadow: 0 0 8px rgba(0, 245, 212, 0.4);
    }

    /* Expander Dark Glass Look */
    [data-testid="stExpander"] {
        background-color: rgba(13, 27, 48, 0.8) !important;
        border: 1px solid rgba(0, 187, 249, 0.3) !important;
        border-radius: 10px !important;
    }
    [data-testid="stExpander"] summary span {
        color: #00f5d4 !important;
        font-weight: 600 !important;
    }

    /* Chat Input & Messages Dark Theme Fix */
    [data-testid="stChatMessage"] {
        background-color: rgba(15, 31, 56, 0.75) !important;
        border: 1px solid rgba(0, 187, 249, 0.2) !important;
        border-radius: 12px !important;
    }
</style>
""", unsafe_allow_html=True)

# 3. Safe API Key Handling
try:
    default_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    default_key = ""

with st.sidebar:
    st.header("⚙️ Cyber-Health Control")
    if default_key:
        api_key = default_key
        st.success("✅ AI Engine Online (Auto-Loaded)")
    else:
        api_key = st.text_input("Apni Gemini API Key daalein:", type="password", placeholder="Paste API Key here...")
        st.info("💡 Key paste karke Enter dabayein.")
    
    st.divider()
    st.markdown("### 🧪 Quick Test Combos")
    st.caption("Copy karke box mein try karein:")
    st.code("Warfarin, Aspirin, Ibuprofen")
    st.code("Atorvastatin, Clarithromycin")
    st.divider()
    st.warning("⚠️ **Medical Disclaimer:** Yeh tool sirf educational aur awareness ke liye hai. Koi bhi dawai lene ya badalne se pehle doctor ki salah zaroor lein.")

# 4. Glowing Cyber Header Banner
st.markdown("""
<div class="cyber-banner">
    <h1><span class="floating-pill">💊</span> MediCheck AI — Cyber-Health Analyzer</h1>
    <p>Next-Gen Multi-Drug Interaction Scanner • Real-Time OpenFDA Engine • Hinglish AI Assistant</p>
</div>
""", unsafe_allow_html=True)

left_col, right_col = st.columns([1.3, 1])

def ask_gemini(key, prompt_text):
    client = genai.Client(api_key=key.strip())
    for model_name in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-3-flash-preview"]:
        try:
            res = client.models.generate_content(model=model_name, contents=prompt_text)
            return res.text
        except Exception as e:
            last_err = e
            continue
    raise last_err

@st.cache_data(show_spinner=False)
def get_drug_info(drug_name):
    url = "https://" + "api.fda.gov/drug/label.json"
    params = {"search": drug_name.strip(), "limit": 1}
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            result = response.json()["results"][0]
            interactions = result.get("drug_interactions", ["Specific interactions database mein nahi mile."])[0]
            warnings = result.get("warnings", ["Koi special warning nahi mili."])[0]
            return interactions, warnings
    except Exception:
        pass
    return None, None

# --- LEFT COLUMN: MULTI-DRUG CHECKER & REPORT ---
with left_col:
    st.subheader("🔍 Multi-Drug Interaction Scanner")
    drugs_input = st.text_input(
        "Dawaiyon ke naam comma (,) lagakar likhein (Kam se kam 2, zyada se zyada 5):",
        placeholder="Jaise: Warfarin, Aspirin, Ibuprofen"
    )

    if st.button("⚡ Analyze All Interactions", use_container_width=True):
        drug_list = [d.strip() for d in drugs_input.split(",") if d.strip()]

        if len(drug_list) < 2:
            st.warning("Bhai, kam se kam 2 dawaiyon ke naam comma (,) lagakar likho!")
        elif len(drug_list) > 5:
            st.warning("Ek baar mein maximum 5 dawaiyan hi check kar sakte hain.")
        else:
            st.session_state.checked_drugs = drug_list
            drug_data = {}
            
            with st.spinner(f"🔬 {len(drug_list)} dawaiyon ka clinical data scan ho raha hai..."):
                for d in drug_list:
                    inter, warn = get_drug_info(d)
                    drug_data[d] = {"interactions": inter, "warnings": warn}

            pairs = list(combinations(drug_list, 2))
            alerts_found = []

            for d1, d2 in pairs:
                inter1 = drug_data[d1]["interactions"] or ""
                inter2 = drug_data[d2]["interactions"] or ""
                if (d2.lower() in inter1.lower()) or (d1.lower() in inter2.lower()):
                    alerts_found.append((d1, d2))

            m1, m2, m3 = st.columns(3)
            m1.metric("Total Dawaiyan", len(drug_list))
            m2.metric("Pairs Scanned", len(pairs))
            m3.metric("Interaction Alerts", len(alerts_found))

            st.divider()

            if alerts_found:
                for d1, d2 in alerts_found:
                    st.error(f"🚨 **HIGH RISK ALERT:** **{d1.capitalize()}** aur **{d2.capitalize()}** ke beech interaction ho sakta hai!")
            else:
                st.success("✅ Database mein in dawaiyon ke beech koi direct major interaction nahi mila (phir bhi warnings padhein).")

            ai_summary_text = "AI Summary ke liye sidebar mein API key daalein."
            if api_key:
                with st.spinner("🤖 Cyber-AI sabhi dawaiyon ka asar aasan Hinglish mein samjha raha hai..."):
                    try:
                        prompt = (
                            f"Analyze the combined use and drug interactions of these medicines: {', '.join(drug_list)}. "
                            "Explain risks, side effects, and precautions in simple Hinglish (Hindi + English) in 5 clear bullet points."
                        )
                        ai_summary_text = ask_gemini(api_key, prompt)
                        st.info("🤖 **AI Smart Analysis (Hinglish):**\n\n" + ai_summary_text)
                    except Exception as e:
                        st.warning(f"AI Server abhi busy hai, 10 second baad dobara click karein. ({e})")

            for d in drug_list:
                with st.expander(f"📄 {d.capitalize()} — Official FDA Clinical Data"):
                    if drug_data[d]["interactions"]:
                        st.write("**Interactions:**", drug_data[d]["interactions"][:600] + "...")
                        st.write("**Warnings:**", drug_data[d]["warnings"][:600] + "...")
                    else:
                        st.write("Is dawai ka data database mein nahi mila.")

            report_content = f"""========================================
MEDICHECK AI — CYBER-HEALTH INTERACTION REPORT
Date & Time: {datetime.now().strftime("%d-%m-%Y %I:%M %p")}
========================================

CHECKED MEDICINES: {', '.join([d.capitalize() for d in drug_list])}
TOTAL PAIRS ANALYZED: {len(pairs)}
ALERTS FOUND: {len(alerts_found)}

--- INTERACTION ALERTS ---
"""
            if alerts_found:
                for d1, d2 in alerts_found:
                    report_content += f"- WARNING: Potential interaction between {d1.capitalize()} and {d2.capitalize()}\n"
            else:
                report_content += "- No direct major interaction found in database.\n"

            report_content += f"\n--- AI SIMPLE SUMMARY (HINGLISH) ---\n{ai_summary_text}\n\n"
            report_content += "========================================\nDISCLAIMER: For educational purposes only. Consult a doctor before taking or stopping any medication.\n========================================"

            st.download_button(
                label="📥 Download Cyber-Health Report (.txt)",
                data=report_content,
                file_name=f"MediCheck_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                mime="text/plain",
                use_container_width=True
            )

# --- RIGHT COLUMN: LIVE AI CHATBOT ---
with right_col:
    st.subheader("💬 AI Pharmacy Assistant")
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Namaste! Main aapka AI Pharmacy Assistant hoon. Dawaiyon ke side effects, dosage, ya interactions ke baare mein kuch bhi poochein!"}
        ]

    chat_box = st.container(height=420, border=True)
    for msg in st.session_state.messages:
        with chat_box.chat_message(msg["role"]):
            st.write(msg["content"])

    user_q = st.chat_input("Apna sawal yahan likhein...")
    if user_q:
        st.session_state.messages.append({"role": "user", "content": user_q})
        with chat_box.chat_message("user"):
            st.write(user_q)

        if not api_key:
            reply = "⚠️ Bhai, pehle left sidebar mein apni **Gemini API Key** paste karo, tabhi main jawab de paunga!"
        else:
            try:
                checked = st.session_state.get("checked_drugs", [])
                context = f"User recently checked these medicines: {', '.join(checked)}. " if checked else ""
                full_prompt = f"You are a helpful pharmacy assistant. Answer in simple Hinglish (mix of Hindi and English). {context}User question: {user_q}"
                reply = ask_gemini(api_key, full_prompt)
            except Exception as e:
                reply = f"Server abhi thoda busy hai, ek baar phir poochein! ({e})"

        st.session_state.messages.append({"role": "assistant", "content": reply})
        with chat_box.chat_message("assistant"):
            st.write(reply)

