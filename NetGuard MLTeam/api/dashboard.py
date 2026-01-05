import streamlit as st
import requests
import numpy as np
import pandas as pd
from datetime import datetime
import json

# Page config
st.set_page_config(
    page_title="NetGuard ML Dashboard",
    page_icon="⚓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    [data-testid="stMetric"] { background-color: #0f172a; padding: 1rem; border-radius: 0.5rem; border: 1px solid #334155; }
    .metric-value { color: #06b6d4; font-weight: bold; }
    .anomaly-high { color: #f87171; }
    .anomaly-normal { color: #22c55e; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "test_history" not in st.session_state:
    st.session_state.test_history = []
if "api_status" not in st.session_state:
    st.session_state.api_status = "Offline"

# Config
API_URL = "http://127.0.0.1:5000/predict"
EXPECTED_FEATURES = 65

# Sidebar
with st.sidebar:
    st.markdown("## ⚓ NetGuard ML")
    st.markdown("**Naval Innovathon**  \nReal-Time Anomaly Detection")
    
    st.divider()
    
    # Navigation
    page = st.radio(
        "Navigation",
        ["Dashboard", "Anomaly Detection", "WAF Rules", "Live Logs", "Alerts", "Settings"],
        label_visibility="collapsed"
    )
    
    st.divider()
    
    # API Status
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("**API Status:**")
    with col2:
        if st.button("🔄 Test", key="test_btn", use_container_width=True):
            try:
                res = requests.post(
                    API_URL,
                    json={"features": [0.5] * EXPECTED_FEATURES},
                    timeout=3
                )
                st.session_state.api_status = "Online" if res.status_code == 200 else "Offline"
            except:
                st.session_state.api_status = "Offline"
    
    status_color = "🟢" if st.session_state.api_status == "Online" else "🔴"
    st.markdown(f"### {status_color} {st.session_state.api_status}")


# ========================
# PAGE: DASHBOARD
# ========================
if page == "Dashboard":
    st.title("🎯 NetGuard ML Dashboard")
    
    # Metrics
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        st.metric("API Status", st.session_state.api_status)
    with col2:
        st.metric("Model Version", "2.0")
    with col3:
        st.metric("Total Tests", len(st.session_state.test_history))
    with col4:
        anomalies = sum(1 for t in st.session_state.test_history if t["is_anomaly"] == 1)
        st.metric("Anomalies", anomalies)
    with col5:
        if st.session_state.test_history:
            normal_pct = ((len(st.session_state.test_history) - anomalies) / len(st.session_state.test_history)) * 100
            st.metric("Normal %", f"{normal_pct:.1f}%")
        else:
            st.metric("Normal %", "—")
    with col6:
        if st.session_state.test_history:
            avg_latency = np.mean([t["latency"] for t in st.session_state.test_history])
            st.metric("Avg Latency", f"{avg_latency:.0f}ms")
        else:
            st.metric("Avg Latency", "—")
    
    st.divider()
    
    # System Status
    st.markdown("## System Status")
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"🖥️ **Backend Server**: {st.session_state.api_status}")
    with col2:
        st.success("✓ **ML Model**: Isolation Forest v2.0 (65-D) - Ready")
    
    st.success("✓ **WAF Integration**: Active Threat Mitigation Rules - Deployed")


# ========================
# PAGE: ANOMALY DETECTION
# ========================
elif page == "Anomaly Detection":
    st.title("🔍 Anomaly Detection & Testing")
    st.markdown("Send traffic feature vectors to ML model for real-time anomaly scoring")
    
    # Preset vectors
    st.markdown("### Preset Test Vectors")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    def call_api(features, test_name):
        try:
            with st.spinner(f"Testing: {test_name}..."):
                start = datetime.now()
                res = requests.post(API_URL, json={"features": features}, timeout=5)
                latency = (datetime.now() - start).total_seconds() * 1000
                
                if res.status_code == 200:
                    result = res.json()
                    st.session_state.test_history.insert(0, {
                        "timestamp": datetime.now().strftime("%H:%M:%S"),
                        "test_name": test_name,
                        "raw_score": result["raw_score"],
                        "anomaly_score": result["anomaly_score"],
                        "is_anomaly": result["is_anomaly"],
                        "latency": latency
                    })
                    st.success(f"✓ {test_name}")
                    return result
                else:
                    st.error(f"API Error: {res.status_code}")
        except Exception as e:
            st.error(f"Failed: {str(e)}")
    
    with col1:
        if st.button("Normal (0.5)", use_container_width=True):
            call_api([0.5] * EXPECTED_FEATURES, "Normal Traffic")
    
    with col2:
        if st.button("Anomalous Spike", use_container_width=True):
            features = [0.1] * EXPECTED_FEATURES
            for i in [5, 17, 32, 48, 57]:
                features[i] = 5.0
            call_api(features, "Anomalous Spike")
    
    with col3:
        if st.button("All Zeros", use_container_width=True):
            call_api([0.0] * EXPECTED_FEATURES, "Edge Case: Zeros")
    
    with col4:
        if st.button("All Ones", use_container_width=True):
            call_api([1.0] * EXPECTED_FEATURES, "Edge Case: Ones")
    
    with col5:
        if st.button("Random", use_container_width=True):
            call_api(np.random.random(EXPECTED_FEATURES).tolist(), "Random Vector")
    
    st.divider()
    
    # Custom features
    st.markdown("### Custom Feature Vector")
    custom_input = st.text_area(
        "Enter 65 comma-separated values (e.g., 0.5, 0.5, 0.5, ...)",
        height=100,
        label_visibility="collapsed"
    )
    
    if st.button("Test Custom Vector", use_container_width=True):
        try:
            features = [float(x.strip()) for x in custom_input.split(",")]
            if len(features) != EXPECTED_FEATURES:
                st.error(f"Expected {EXPECTED_FEATURES} values, got {len(features)}")
            else:
                call_api(features, "Custom Vector")
        except ValueError:
            st.error("Invalid input. Use comma-separated numbers.")
    
    st.divider()
    
    # Results
    if st.session_state.test_history:
        st.markdown("### Latest Prediction Result")
        latest = st.session_state.test_history[0]
        
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Raw Score", f"{latest['raw_score']:.6f}")
        with col2:
            st.metric("Anomaly Score", f"{latest['anomaly_score']:.6f}")
        with col3:
            classification = "🔴 Anomaly" if latest["is_anomaly"] == 1 else "🟢 Normal"
            st.metric("Classification", classification)
        with col4:
            confidence = abs(latest["anomaly_score"]) * 100
            st.metric("Confidence", f"{confidence:.1f}%")
        with col5:
            st.metric("Latency", f"{latest['latency']:.0f}ms")


# ========================
# PAGE: WAF RULES
# ========================
elif page == "WAF Rules":
    st.title("🛡️ WAF Rule Management")
    st.markdown("AI-Generated Defense Rules based on anomaly detection results")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("""
        **Rule #1: High Anomaly Score Blocking**
        
        Block traffic with anomaly score > 0.8 (High Risk)
        """)
        if st.button("Deploy Rule #1", use_container_width=True):
            st.success("✓ Rule #1 deployed: Blocking high-risk traffic (>0.8)")
    
    with col2:
        st.warning("""
        **Rule #2: Rate Limiting (Medium Risk)**
        
        Rate-limit sources with score 0.4-0.8, escalate to SOC
        """)
        if st.button("Deploy Rule #2", use_container_width=True):
            st.success("✓ Rule #2 deployed: Rate-limiting medium-risk sources")
    
    with col3:
        st.info("""
        **Rule #3: Behavioral Monitoring**
        
        Monitor and log patterns for anomaly score < 0.4
        """)
        if st.button("Deploy Rule #3", use_container_width=True):
            st.success("✓ Rule #3 deployed: Monitoring low-risk patterns")


# ========================
# PAGE: LIVE LOGS
# ========================
elif page == "Live Logs":
    st.title("📊 Live ML Inference Logs")
    
    # Stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Tests", len(st.session_state.test_history))
    with col2:
        anomalies = sum(1 for t in st.session_state.test_history if t["is_anomaly"] == 1)
        st.metric("Anomalies", anomalies)
    with col3:
        if st.session_state.test_history:
            avg_latency = np.mean([t["latency"] for t in st.session_state.test_history])
            st.metric("Avg Latency", f"{avg_latency:.0f}ms")
        else:
            st.metric("Avg Latency", "—")
    with col4:
        if st.session_state.test_history:
            st.metric("Last Test", st.session_state.test_history[0]["timestamp"])
        else:
            st.metric("Last Test", "—")
    
    st.divider()
    
    # Table
    if st.session_state.test_history:
        df = pd.DataFrame([
            {
                "Timestamp": t["timestamp"],
                "Test Name": t["test_name"],
                "Anomaly Score": f"{t['anomaly_score']:.4f}",
                "Classification": "⚠️ Anomaly" if t["is_anomaly"] == 1 else "✓ Normal",
                "Latency (ms)": f"{t['latency']:.0f}"
            }
            for t in st.session_state.test_history
        ])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Awaiting test results...")


# ========================
# PAGE: ALERTS
# ========================
elif page == "Alerts":
    st.title("⚠️ Threat Alerts & Escalations")
    st.markdown("High-priority anomalies requiring immediate action")
    
    anomalies = [t for t in st.session_state.test_history if t["is_anomaly"] == 1]
    
    if anomalies:
        for alert in anomalies:
            score = alert["anomaly_score"]
            if score > 0.8:
                risk = "🔴 **HIGH RISK**"
                color = "red"
            elif score > 0.4:
                risk = "🟡 **MEDIUM RISK**"
                color = "orange"
            else:
                risk = "🔵 **LOW RISK**"
                color = "blue"
            
            st.markdown(f"""
            {risk} - Score: `{score:.4f}`
            
            **Timestamp:** {alert['timestamp']} | **Test:** {alert['test_name']}
            """)
            st.button("Escalate to SOC", key=f"escalate_{alert['timestamp']}")
            st.divider()
    else:
        st.success("✓ No alerts at this time. System operating normally.")


# ========================
# PAGE: SETTINGS
# ========================
elif page == "Settings":
    st.title("⚙️ System Configuration")
    
    st.markdown("### Backend Configuration")
    st.info(f"""
    **API Endpoint:** {API_URL}
    
    **Model:** Isolation Forest v2.0
    
    **Features:** 65-Dimensional Vector
    
    **Detection Type:** Real-Time Anomaly Scoring
    """)
    
    st.divider()
    st.markdown("### Threshold Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        high_threshold = st.slider("High Risk (Block):", 0.0, 1.0, 0.8, 0.01)
    with col2:
        medium_threshold = st.slider("Medium Risk (Alert):", 0.0, 1.0, 0.4, 0.01)
    
    if st.button("Save Thresholds", use_container_width=True):
        st.success(f"✓ Thresholds updated: High={high_threshold}, Medium={medium_threshold}")
    
    st.divider()
    st.markdown("### Connection Test")
    if st.button("Test API Connection", use_container_width=True):
        try:
            res = requests.post(
                API_URL,
                json={"features": [0.5] * EXPECTED_FEATURES},
                timeout=3
            )
            if res.status_code == 200:
                st.success("✓ API connection successful! Backend is live.")
            else:
                st.error(f"API returned {res.status_code}")
        except Exception as e:
            st.error(f"Connection failed: {str(e)}")
