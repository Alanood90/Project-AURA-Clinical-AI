import streamlit as st
import pandas as pd
import re
import base64

# 1. DATABASE & LOGIC SETUP
try:
    data = pd.read_csv("train.csv")
except FileNotFoundError:
    st.error("⚠️ System Error: 'train.csv' not found. Ensure it is in the root directory.")
    st.stop()

# --- SURGICAL KNOWLEDGE BASE ---
surgical_protocols = {
    "Frontal": "Standard pterional approach. Monitor for personality or motor changes. High focus on preserving the superior sagittal sinus.",
    "Temporal": "Subtemporal or transtemporal approach. Caution near the Sylvian fissure and speech centers.",
    "Parietal": "Superior parietal lobule approach. Mapping required to avoid sensory loss.",
    "Occipital": "Prone positioning. Focus on preserving visual pathways (optic radiations).",
    "Cerebellum": "Suboccipital craniectomy. Monitor for hydrocephalus and lower cranial nerve involvement."
}

surgical_risks = {
    "Frontal": "High risk of Executive Function deficit or Anosmia (loss of smell).",
    "Temporal": "Risk of Wernicke’s Aphasia (speech understanding) or Memory impairment.",
    "Parietal": "Risk of Hemispatial Neglect or localized sensory processing issues.",
    "Occipital": "Risk of Cortical Blindness or visual field defects (Hemianopsia).",
    "Cerebellum": "Risk of Cerebellar Mutism or permanent coordination (Ataxia) issues."
}

# --- WEB PAGE CONFIG & THEME ---
st.set_page_config(page_title="Project AURA | Lead Engineer Alanoud", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0e1117; }
    
    /* EXPLAINER BOX STYLE */
    .explainer-box {
        background-color: #1a1c24;
        padding: 25px;
        border-radius: 12px;
        border-left: 6px solid #00b4d8;
        margin-bottom: 30px;
        line-height: 1.6;
        color: #e0e0e0;
    }
    .aura-title { color: #00b4d8; font-size: 1.8rem; font-weight: 800; margin-bottom: 10px; }

    /* SIDEBAR & WARNING STYLE */
    .advisory-box { background-color: #211d12; color: #ffcc00; padding: 12px; border-radius: 8px; border: 1px solid #ffcc00; font-size: 0.85rem; margin-top: 10px; }
    h1 { color: #ffffff; font-weight: 800; font-size: 3.2rem; margin-bottom: 0px; }
    [data-testid="stSidebar"] { background-color: #161b22 !important; }
    [data-testid="stChatMessage"] { border-radius: 15px; margin-bottom: 10px; }
    </style>
    """, unsafe_allow_html=True)

# --- SESSION STATE MANAGEMENT ---
if "all_chats" not in st.session_state:
    st.session_state.all_chats = {} 
if "current_patient" not in st.session_state:
    st.session_state.current_patient = "New Case"

# --- SIDEBAR: PATIENT ARCHIVE & SEARCH ---
st.sidebar.markdown("### 🗄️ Patient Archives")
search_query = st.sidebar.text_input("🔍 Search Patients", "").lower()

if st.sidebar.button("➕ Start New Patient Case"):
    st.session_state.current_patient = "New Case"
    st.rerun()

st.sidebar.markdown("---")

# List Existing Patient Chats
for p_name in list(st.session_state.all_chats.keys()):
    if search_query in p_name.lower():
        if st.sidebar.button(f"👤 {p_name}", key=f"btn_{p_name}"):
            st.session_state.current_patient = p_name
            st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("""<div class="advisory-box"><b>⚠️ Warning:</b> Decisions by MD only.</div>""", unsafe_allow_html=True)

# --- HEADER WITH LOGO ---
col_title, col_logo = st.columns([2.5, 1.5])
with col_title:
    st.title("Project AURA: Clinical AI")
    st.markdown(f"<p style='color:#00b4d8; font-size:1.2rem; font-weight:600;'>Active File: {st.session_state.current_patient}</p>", unsafe_allow_html=True)

with col_logo:
    try:
        with open("aura_logo.png", "rb") as f:
            data_uri = base64.b64encode(f.read()).decode('utf-8')
        st.markdown(f'<div style="margin-top:-95px; margin-left:-90px;"><img src="data:image/png;base64,{data_uri}" width="350"></div>', unsafe_allow_html=True)
    except: st.write("📌 *Logo*")

# --- RESTORED SYSTEM EXPLANATION ---
st.markdown(f"""
<div class="explainer-box">
    <div class="aura-title">Welcome to Project AURA</div>
    AURA (<b>Alanoud's Unified Research Assistant</b>) is a high-performance clinical engine designed to assist in neurological research. 
    By querying over <b>250,000 matching records</b>, AURA provides data-driven surgical protocols and anatomical risk assessments.
</div>
""", unsafe_allow_html=True)

# --- CHAT DISPLAY ---
if st.session_state.current_patient not in st.session_state.all_chats:
    st.session_state.all_chats[st.session_state.current_patient] = [{"role": "assistant", "content": "Consultant AURA active. Please provide patient details (Name, Age, Location)."}]

current_messages = st.session_state.all_chats[st.session_state.current_patient]

for msg in current_messages:
    with st.chat_message(msg["role"]): st.markdown(msg["content"])

# --- INPUT & RESPONSE LOGIC ---
if user_query := st.chat_input("Enter clinical data..."):
    # 1. Extraction: Find Age and Location
    age_match = re.search(r'\b\d{1,2}\b', user_query)
    age = int(age_match.group()) if age_match else 45
    loc = "Frontal"
    for k in surgical_protocols.keys():
        if k.lower() in user_query.lower(): loc = k

    # 2. Name Detection (Only for 'New Case')
    name_found = None
    if st.session_state.current_patient == "New Case":
        words = re.findall(r'\b[A-Z][a-z]+\b', user_query)
        forbidden = ["Patient", "The", "Name", "Case", "This", "Lobe", "Frontal", "Temporal", "Parietal", "Occipital", "Cerebellum", "What", "Aura"]
        names = [w for w in words if w not in forbidden]
        if names:
            name_found = names[0]

    # 3. Calculation & Analysis
    filtered = data[data['Tumor_Location'] == loc]
    similar = filtered[(filtered['Age'] >= age - 5) & (filtered['Age'] <= age + 5)]
    avg_success = similar['Survival_Rate(%)'].mean() if not similar.empty else 0
    
    is_plan = any(w in user_query.lower() for w in ["plan", "approach", "surgery", "risk", "steps", "treatment", "recommended"])
    
    display_name = name_found if name_found else st.session_state.current_patient

    if is_plan:
        response = f"""### 📋 Surgical Strategy: {display_name}
**Target Region:** {loc} Lobe | **Patient Age:** {age}

**1. Recommended Approach:**
> {surgical_protocols[loc]}

**2. Critical Risk Assessment:**
* **Anatomical Risks:** {surgical_risks[loc]}
* **Standard Risks:** Hemorrhage, infection, neurological deficit.

**3. Statistical Prognosis:**
* Predicted Success: **{avg_success:.1f}%**
* Analysis Scope: **{len(similar):,}** similar records.

**4. Engineering Note:**
* Intraoperative mapping recommended for functional preservation.
"""
    else:
        response = f"🟢 **Analysis for {display_name}:** A {age} y/o in the {loc} lobe shows a statistical success rate of **{avg_success:.1f}%** based on **{len(similar):,}** matching cases."

    # 4. Save and Rerun
    if name_found:
        st.session_state.all_chats[name_found] = st.session_state.all_chats.pop("New Case")
        st.session_state.all_chats[name_found].append({"role": "user", "content": user_query})
        st.session_state.all_chats[name_found].append({"role": "assistant", "content": response})
        st.session_state.current_patient = name_found
    else:
        st.session_state.all_chats[st.session_state.current_patient].append({"role": "user", "content": user_query})
        st.session_state.all_chats[st.session_state.current_patient].append({"role": "assistant", "content": response})
    
    st.rerun()
