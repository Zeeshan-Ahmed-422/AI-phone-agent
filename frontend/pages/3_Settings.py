import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

st.title("⚙️ Settings")

# Business Information
st.subheader("🏢 Business Information")

with st.form("business_info"):
    business_name = st.text_input(
        "Business Name",
        value="AI Phone Agent",
        help="This will be used in call greetings"
    )
    
    business_hours = st.text_input(
        "Business Hours",
        value="9 AM - 5 PM, Monday to Friday",
        help="Displayed to callers when asked"
    )
    
    emergency_contact = st.text_input(
        "Emergency Transfer Number",
        placeholder="+1234567890",
        help="Calls marked as emergency will be transferred to this number"
    )
    
    if st.form_submit_button("💾 Save Business Info", use_container_width=True):
        settings_to_update = [
            {"key": "business_name", "value": business_name},
            {"key": "business_hours", "value": business_hours},
            {"key": "emergency_contact", "value": emergency_contact}
        ]
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/settings/bulk",
                json=settings_to_update
            )
            
            if response.status_code == 200:
                st.success("✅ Settings saved successfully!")
            else:
                st.error(f"Error saving settings: {response.text}")
        except Exception as e:
            st.error(f"Error: {str(e)}")

st.markdown("---")

# API Configuration
st.subheader("🔑 API Configuration")

st.info("""
**Important:** API keys should be set in your `.env` file, not in this dashboard.

Edit the `.env` file in your `backend/` folder with:
- VAPI_API_KEY
- OPENAI_API_KEY
- TWILIO_ACCOUNT_SID
- TWILIO_AUTH_TOKEN
- TWILIO_PHONE_NUMBER
- SUPABASE_URL (optional)
- SUPABASE_KEY (optional)
- GOOGLE_CALENDAR_CREDENTIALS (optional)

Then restart the backend server.
""")

st.markdown("---")

# Test Configuration
st.subheader("🧪 Test Your Setup")

col_test1, col_test2 = st.columns(2)

with col_test1:
    if st.button("🔍 Check Backend Connection", use_container_width=True):
        try:
            response = requests.get(f"{BACKEND_URL}/health")
            if response.status_code == 200:
                st.success("✅ Backend is running!")
            else:
                st.error("❌ Backend returned an error")
        except:
            st.error("❌ Cannot connect to backend")

with col_test2:
    if st.button("📊 View Call Statistics", use_container_width=True):
        try:
            response = requests.get(f"{BACKEND_URL}/api/calls/stats/summary")
            if response.status_code == 200:
                stats = response.json()
                st.json(stats)
            else:
                st.error("Error fetching stats")
        except Exception as e:
            st.error(f"Error: {str(e)}")

st.markdown("---")

# System Information
st.subheader("ℹ️ System Information")

col_sys1, col_sys2 = st.columns(2)

with col_sys1:
    st.markdown("""
    **Version:** 1.0.0  
    **Backend URL:** {0}  
    **Database:** SQLite
    """.format(BACKEND_URL))

with col_sys2:
    st.markdown("""
    **Features:**
    - ✅ AI Phone Agent (VAPI)
    - ✅ Call Logging
    - ✅ Appointment Booking
    - ✅ SMS Notifications (Twilio)
    - ⚠️ Calendar Integration (Optional)
    """)

st.markdown("---")

# Setup Assistant
with st.expander("🚀 Run Initial Setup"):
    st.write("""
    This will create a VAPI assistant and link your phone number.
    Only run this once when setting up a new instance.
    """)
    
    if st.button("Run Setup Now", type="primary", use_container_width=True):
        with st.spinner("Setting up VAPI assistant..."):
            try:
                response = requests.post(f"{BACKEND_URL}/setup")
                result = response.json()
                
                if result.get("success"):
                    st.success("✅ Setup completed!")
                    st.json(result)
                else:
                    st.error(f"❌ Setup failed: {result.get('error')}")
                    st.write("**Common issues:**")
                    st.write("- Check that all API keys are correctly set in .env")
                    st.write("- Ensure your Twilio phone number is verified")
                    st.write("- Verify VAPI account has sufficient credits")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# Documentation Links
st.markdown("---")
st.subheader("📚 Documentation")

col_doc1, col_doc2, col_doc3 = st.columns(3)

with col_doc1:
    st.markdown("[🔗 VAPI Docs](https://docs.vapi.ai)")

with col_doc2:
    st.markdown("[🔗 Twilio Docs](https://www.twilio.com/docs)")

with col_doc3:
    st.markdown("[🔗 OpenAI Docs](https://platform.openai.com/docs)")