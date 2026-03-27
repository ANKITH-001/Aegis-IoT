import streamlit as st
import requests
import pyttsx3
import time
import random

# --- 1. CONNECTION CONFIGURATION ---
# Using your confirmed working IP address
PHONE_IP = "10.64.224.89:8080"
URL_ACC = f"http://{PHONE_IP}/get?accZ"

# Thresholds for the Intelligence Logic
FALL_THRESHOLD = -12.0
GAS_CRITICAL_PPM = 75.0
GAS_WARNING_SECONDS = 15.0

# Initialize Voice Engine
try:
    engine = pyttsx3.init()
except Exception:
    engine = None

# --- 2. DASHBOARD UI SETUP ---
st.set_page_config(page_title="IITH Industrial Safety Twin", layout="wide")

# Sidebar for Team Branding
with st.sidebar:
    st.title("🛡️ Aegis-IoT")
    st.subheader("IITH Hackathon 2026")
    st.markdown("---")
    st.write("**Team Members:**")
    st.write("1. Ankith")
    st.write("2. Yashasvi Yadav")
    st.write("3. Vishnu Tiwari")
    st.write("4. Manisha")
    st.markdown("---")
    st.info("Architecture: Distributed Edge Node (Smartphone) + Central Digital Twin (Laptop)")

st.title("🏭 Aegis-IoT: Intelligent Environment Controller")
st.markdown("### Predictive Industrial Safety System")

# Initialize Session States
if 'running' not in st.session_state:
    st.session_state.running = False
if 'vibration_history' not in st.session_state:
    st.session_state.vibration_history = [0.0] * 30
if 'gas_level' not in st.session_state:
    st.session_state.gas_level = 72.0
if 'last_event' not in st.session_state:
    st.session_state.last_event = "System Idle"

# Control Buttons
col_btn1, col_btn2 = st.columns(2)
with col_btn1:
    if st.button("▶️ START SAFETY TWIN", use_container_width=True):
        st.session_state.running = True
        st.session_state.last_event = "Monitoring Started"
with col_btn2:
    if st.button("⏹️ STOP SAFETY TWIN", use_container_width=True):
        st.session_state.running = False
        st.session_state.last_event = "Manual Shutdown"

st.markdown("---")
col_chart, col_intel = st.columns([2, 1])

# --- 3. HELPER FUNCTIONS ---

def fetch_edge_data():
    """Fetches real-time vibration data from the smartphone."""
    try:
        resp = requests.get(URL_ACC, timeout=0.5)
        data = resp.json()
        return float(data['buffer']['accZ']['value'][0])
    except Exception:
        # Fallback to minor jitter if phone is momentarily disconnected
        return random.uniform(-0.5, 0.5)

def voice_notify(message):
    """Sends voice alerts to the worker's earbuds."""
    if engine:
        try:
            engine.say(message)
            engine.runAndWait()
        except:
            pass

# --- 4. THE MAIN MONITORING LOOP ---

if st.session_state.running:
    # A. Data Acquisition
    acc_z = fetch_edge_data()
    st.session_state.gas_level += 0.45  # Simulate gas accumulation
    
    # B. Update History
    st.session_state.vibration_history.append(acc_z)
    st.session_state.vibration_history = st.session_state.vibration_history[-30:]
    
    # C. Predictive Analytics
    # Formula: Time = (Critical - Current) / Rate
    time_to_failure = max((GAS_CRITICAL_PPM - st.session_state.gas_level) / 0.8, 0.0)

    # D. Display Visuals
    with col_chart:
        st.subheader("Live Worker Vibration (Edge Node)")
        st.line_chart(st.session_state.vibration_history)
        st.write(f"Current Z-Accel: **{acc_z:.2f} m/s²**")

    with col_intel:
        st.subheader("Twin Intelligence")
        st.metric("Predicted Gas Level", f"{st.session_state.gas_level:.1f} PPM")
        st.metric("Time to Failure", f"{int(time_to_failure)}s")
        
        # E. Decision Logic & Interventions
        if acc_z < FALL_THRESHOLD:
            st.error("🚨 CRITICAL: FALL DETECTED!")
            st.session_state.last_event = "EMERGENCY: Worker Down"
            st.session_state.running = False  # Freeze for demo
            voice_notify("Emergency. Worker down detected in Sector 4. Medical team alerted.")
            st.rerun()

        elif time_to_failure < GAS_WARNING_SECONDS:
            st.warning("⚠️ PREDICTIVE ALERT: GAS LEAK")
            st.session_state.last_event = "Gas Prediction Warning"
            voice_notify(f"Warning. Gas leak predicted in {int(time_to_failure)} seconds. Evacuate now.")
        
        else:
            st.success("✅ Status: Normal Operations")

    # Force the app to refresh every 300ms
    time.sleep(0.3)
    st.rerun()

else:
    with col_chart:
        st.info("Monitoring Paused. Press START to begin tracking.")
    with col_intel:
        st.write(f"**Last Recorded Event:** {st.session_state.last_event}")
        if st.session_state.gas_level > 10:
             if st.button("Reset Gas Simulation"):
                 st.session_state.gas_level = 10.0
                 st.rerun()
