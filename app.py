import streamlit as st
import requests
from itertools import combinations
from datetime import datetime
from google import genai

# 1. Page Configuration
st.set_page_config(page_title="MediCheck AI Pro", page_icon="💊", layout="wide")

# 2. Custom CSS (Modern Medical Dashboard Look & Effects)
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
    }
    .main-banner {
        background: linear-gradient(135deg, #0f4c81 0%, #008080 100%);
        padding: 25px;
        border-radius: 15px;
        color: white;
        margin-top: 10px;
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    }
    .main-banner h1 {
        color: white !important;
        margin: 0;
        font-size: 2.1rem;
    }
    .main-banner p {
        color: #e0f7fa;
        margin-top: 5px;
        font-size: 1rem;
    }
    .stButton>button {
        border-radius: 10px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,128,128,0.3);
    }
</style>
""", unsafe_allow_html=True)

# 3. Safe API Key Handling
try:
    default_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    default_key = ""

with st.sidebar:
    st.header("⚙️ MediCheck Settings")
    if default_key:
        api_key = default_key
        st.success("✅ AI Engine Connected (Auto-Loaded)")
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

# 4. Header Banner
st.markdown("""
<div class="main-banner">
    <h1>💊 MediCheck AI — Smart Multi-Drug Analyzer</h1>
    <p>Ek saath 2 se 5 dawaiyon ke interactions check karein, AI Hinglish summary payein, aur report download karein.</p>
</div>
""", unsafe_allow_html=True)

left_col, right_col = st.columns([1.3, 1])

# Smart AI Call Function (Agar ek model busy ho toh doosra try karega)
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
    st.subheader("🔍 Multi-Drug Interaction Checker")
    drugs_input = st.text_input(
        "Dawaiyon ke naam comma (,) lagakar likhein (Kam se kam 2, zyada se zyada 5):",
        placeholder="Jaise: Warfarin, Aspirin, Ibuprofen"
    )

    if st.button("Analyze All Interactions 🔍", type="primary", use_container_width=True):
        drug_list = [d.strip() for d in drugs_input.split(",") if d.strip()]

        if len(drug_list) < 2:
            st.warning("Bhai, kam se kam 2 dawaiyon ke naam comma (,) lagakar likho!")
        elif len(drug_list) > 5:
            st.warning("Ek baar mein maximum 5 dawaiyan hi check kar sakte hain.")
        else:
            st.session_state.checked_drugs = drug_list
            drug_data = {}
            
            with st.spinner(f"{len(drug_list)} dawaiyon ka medical data nikala ja raha hai..."):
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
            m2.metric("Pairs Checked", len(pairs))
            m3.metric("Interaction Alerts", len(alerts_found))

            st.divider()

            if alerts_found:
                for d1, d2 in alerts_found:
                    st.error(f"🚨 **High Alert:** **{d1.capitalize()}** aur **{d2.capitalize()}** ke beech interaction ho sakta hai!")
            else:
                st.success("✅ Database mein in dawaiyon ke beech koi direct major interaction nahi mila (phir bhi warnings padhein).")

            ai_summary_text = "AI Summary ke liye sidebar mein API key daalein."
            if api_key:
                with st.spinner("🤖 AI sabhi dawaiyon ka asar aasan Hinglish mein samjha raha hai..."):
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
                with st.expander(f"📄 {d.capitalize()} — Official FDA Details"):
                    if drug_data[d]["interactions"]:
                        st.write("**Interactions:**", drug_data[d]["interactions"][:600] + "...")
                        st.write("**Warnings:**", drug_data[d]["warnings"][:600] + "...")
                    else:
                        st.write("Is dawai ka data database mein nahi mila.")

            report_content = f"""========================================
MEDICHECK AI — DRUG INTERACTION REPORT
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
                label="📥 Download Medical Report (.txt)",
                data=report_content,
                file_name=f"MediCheck_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                mime="text/plain",
                use_container_width=True
            )

# --- RIGHT COLUMN: LIVE AI CHATBOT ---
with right_col:
    st.subheader("💬 AI Pharmacy Chatbot")
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Namaste! Main aapka AI Pharmacy Assistant hoon. Dawaiyon ke side effects, dosage, ya interactions ke baare mein kuch bhi poochein!"}
        ]

    chat_box = st.container(height=420)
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
