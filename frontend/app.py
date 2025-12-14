import streamlit as st
import requests
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# Page config
st.set_page_config(
    page_title="AI Phone Agent Dashboard",
    page_icon="📞",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stat-number {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .stat-label {
        font-size: 0.9rem;
        color: #666;
        text-transform: uppercase;
    }
    </style>
""", unsafe_allow_html=True)

# Helper functions
def get_call_stats():
    """Fetch call statistics from backend"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/calls/stats/summary")
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def get_recent_calls(limit=10):
    """Fetch recent calls"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/calls/?limit={limit}")
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []

def get_upcoming_appointments(limit=10):
    """Fetch upcoming appointments"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/appointments/?limit={limit}")
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []

# Main app
def main():
    # Sidebar
    st.sidebar.image("https://via.placeholder.com/150x50?text=AI+Phone+Agent", use_container_width=True)
    st.sidebar.title("Navigation")
    
    # Check backend health
    try:
        health = requests.get(f"{BACKEND_URL}/health")
        if health.status_code == 200:
            st.sidebar.success("✅ Backend Connected")
        else:
            st.sidebar.error("❌ Backend Error")
    except:
        st.sidebar.error("❌ Backend Offline")
        st.error("⚠️ Cannot connect to backend. Please ensure the FastAPI server is running at " + BACKEND_URL)
        st.code(f"cd backend && uvicorn app.main:app --reload", language="bash")
        return
    
    # Main content
    st.markdown('<div class="main-header">📞 AI Phone Agent Dashboard</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Quick stats
    stats = get_call_stats()
    
    if stats:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="stat-number">{stats['total_calls']}</div>
                    <div class="stat-label">Total Calls</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            emergency_calls = stats['calls_by_type'].get('emergency', 0)
            st.markdown(f"""
                <div class="metric-card">
                    <div class="stat-number">{emergency_calls}</div>
                    <div class="stat-label">Emergency Calls</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            appointment_calls = stats['calls_by_type'].get('appointment', 0)
            st.markdown(f"""
                <div class="metric-card">
                    <div class="stat-number">{appointment_calls}</div>
                    <div class="stat-label">Appointment Calls</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col4:
            avg_duration = int(stats.get('average_duration_seconds', 0))
            minutes = avg_duration // 60
            seconds = avg_duration % 60
            st.markdown(f"""
                <div class="metric-card">
                    <div class="stat-number">{minutes}:{seconds:02d}</div>
                    <div class="stat-label">Avg Duration</div>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Two column layout
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        st.subheader("📋 Recent Calls")
        
        calls = get_recent_calls()
        
        if calls:
            for call in calls:
                with st.expander(f"📞 {call['caller_phone']} - {call['call_type'] or 'Unknown'} ({call['status']})"):
                    col_a, col_b = st.columns(2)
                    
                    with col_a:
                        st.write(f"**Call ID:** {call['call_id'][:8]}...")
                        st.write(f"**Type:** {call['call_type'] or 'N/A'}")
                        st.write(f"**Status:** {call['status']}")
                    
                    with col_b:
                        created = datetime.fromisoformat(call['created_at'].replace('Z', '+00:00'))
                        st.write(f"**Date:** {created.strftime('%B %d, %Y')}")
                        st.write(f"**Time:** {created.strftime('%I:%M %p')}")
                        if call['duration']:
                            st.write(f"**Duration:** {call['duration']}s")
                    
                    if call['summary']:
                        st.markdown("**Summary:**")
                        st.info(call['summary'])
                    
                    if call['transcript']:
                        with st.expander("View Transcript"):
                            st.text(call['transcript'])
        else:
            st.info("No calls yet. Your AI agent is ready to receive calls!")
    
    with col_right:
        st.subheader("📅 Upcoming Appointments")
        
        appointments = get_upcoming_appointments(5)
        
        if appointments:
            for apt in appointments:
                apt_date = datetime.fromisoformat(apt['appointment_date'].replace('Z', '+00:00'))
                
                status_color = {
                    "scheduled": "🟢",
                    "confirmed": "🔵",
                    "cancelled": "🔴",
                    "completed": "✅"
                }.get(apt['status'], "⚪")
                
                st.markdown(f"""
                    **{status_color} {apt['customer_name']}**  
                    📞 {apt['customer_phone']}  
                    📅 {apt_date.strftime('%b %d, %Y at %I:%M %p')}  
                    🔧 {apt['service_type'] or 'General'}
                """)
                st.markdown("---")
        else:
            st.info("No upcoming appointments")
    
    st.markdown("---")
    
    # Setup section
    with st.expander("🚀 Initial Setup"):
        st.write("Click the button below to set up your VAPI assistant (only needed once)")
        
        if st.button("Run Setup", type="primary"):
            with st.spinner("Setting up VAPI assistant..."):
                try:
                    response = requests.post(f"{BACKEND_URL}/setup")
                    result = response.json()
                    
                    if result.get("success"):
                        st.success("✅ Setup completed successfully!")
                        st.json(result)
                    else:
                        st.error(f"❌ Setup failed: {result.get('error')}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()