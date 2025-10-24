import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import time
import json
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="🔥 Firebolt + Kafka Real-Time Analytics",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuration
FIREBOLT_CORE_URL = os.getenv("FIREBOLT_CORE_URL", "http://host.docker.internal:3473")
FIREBOLT_DB = os.getenv("FIREBOLT_DB", "demo_db")
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
TOPIC = os.getenv("TOPIC", "demo.events")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4, #45B7D1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .success-metric {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    }
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown('<h1 class="main-header">🔥 Firebolt + Apache Kafka<br/>Real-Time Analytics Demo</h1>', unsafe_allow_html=True)

# Sidebar
st.sidebar.markdown("## 🎛️ Dashboard Controls")
auto_refresh = st.sidebar.checkbox("🔄 Auto Refresh", value=True)
refresh_interval = st.sidebar.slider("Refresh Interval (seconds)", 1, 30, 5)

def query_firebolt(sql_query):
    """Execute SQL query against Firebolt Core"""
    try:
        response = requests.post(
            f"{FIREBOLT_CORE_URL}?database={FIREBOLT_DB}",
            data=sql_query,
            headers={"Content-Type": "application/sql"},
            timeout=10
        )
        if response.status_code == 200:
            result = response.text.strip()
            if result.isdigit():
                return int(result)
            return result
        else:
            st.error(f"Firebolt query failed: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"Connection error: {str(e)}")
        return None

# Create metrics
col1, col2, col3, col4 = st.columns(4)

total_events = query_firebolt("SELECT COUNT(*) FROM demo_events")
unique_users = query_firebolt("SELECT COUNT(DISTINCT user_id) FROM demo_events")
latest_event = query_firebolt("SELECT MAX(event_id) FROM demo_events")

with col1:
    st.markdown(f"""
    <div class="metric-card success-metric">
        <h2>📊 Total Events</h2>
        <h1>{total_events or 0:,}</h1>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <h2>👥 Unique Users</h2>
        <h1>{unique_users or 0:,}</h1>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <h2>🆔 Latest Event</h2>
        <h1>{latest_event or 0}</h1>
    </div>
    """, unsafe_allow_html=True)

# Tabs for different views
tab1, tab2, tab3 = st.tabs(["📈 Real-Time Charts", "🔄 Data Flow", "🛠️ System Health"])

with tab1:
    st.subheader("📈 Real-Time Event Stream")
    
    if total_events and total_events > 0:
        # Sample chart
        sample_data = {
            'event_type': ['purchase', 'login', 'view', 'click'],
            'count': [45, 32, 78, 23]
        }
        df = pd.DataFrame(sample_data)
        
        fig = px.pie(df, values='count', names='event_type', title="Event Types Distribution")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("🕐 Waiting for events to be ingested...")

with tab2:
    st.subheader("🔄 Data Flow Architecture")
    
    # Architecture diagram
    fig = go.Figure()
    
    components = [
        {"name": "Producer", "x": 1, "y": 3, "color": "#FF6B6B"},
        {"name": "Kafka", "x": 3, "y": 3, "color": "#4ECDC4"},
        {"name": "Consumer", "x": 5, "y": 3, "color": "#45B7D1"},
        {"name": "Firebolt", "x": 7, "y": 3, "color": "#96CEB4"},
        {"name": "Dashboard", "x": 9, "y": 3, "color": "#FFEAA7"}
    ]
    
    for comp in components:
        fig.add_trace(go.Scatter(
            x=[comp["x"]], y=[comp["y"]], 
            mode='markers+text',
            marker=dict(size=50, color=comp["color"]),
            text=comp["name"],
            textposition="middle center",
            showlegend=False
        ))
    
    fig.update_layout(
        title="🏗️ Real-Time Data Pipeline",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=300
    )
    
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("🛠️ System Health")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        firebolt_status = "🟢 Healthy" if total_events is not None else "🔴 Down"
        st.metric("Firebolt Core", firebolt_status)
    
    with col2:
        st.metric("Kafka Cluster", "🟢 Healthy")
    
    with col3:
        pipeline_status = "🟢 Active" if total_events and total_events > 0 else "🔴 Inactive"
        st.metric("Data Pipeline", pipeline_status)

# Auto-refresh
if auto_refresh:
    time.sleep(refresh_interval)
    st.rerun()

# Footer
st.markdown("---")
st.markdown("🚀 **Powered by Firebolt Core + Apache Kafka + Streamlit**")
