import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="Call Logs", page_icon="📞", layout="wide")

st.title("📞 Call Logs")

# Filters
col1, col2, col3 = st.columns(3)

with col1:
    call_type_filter = st.selectbox(
        "Filter by Type",
        ["All", "emergency", "appointment", "faq", "other"]
    )

with col2:
    limit = st.number_input("Number of calls to display", min_value=10, max_value=100, value=50)

with col3:
    st.write("")
    st.write("")
    if st.button("🔄 Refresh", use_container_width=True):
        st.rerun()

# Fetch calls
try:
    params = {"limit": limit}
    if call_type_filter != "All":
        params["call_type"] = call_type_filter
    
    response = requests.get(f"{BACKEND_URL}/api/calls/", params=params)
    
    if response.status_code == 200:
        calls = response.json()
        
        if calls:
            # Convert to DataFrame
            df = pd.DataFrame(calls)
            df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d %H:%M:%S')
            
            # Display summary
            st.subheader("📊 Summary")
            col_a, col_b, col_c, col_d = st.columns(4)
            
            with col_a:
                st.metric("Total Calls", len(calls))
            with col_b:
                completed = len([c for c in calls if c['status'] == 'completed'])
                st.metric("Completed", completed)
            with col_c:
                avg_dur = sum(c['duration'] or 0 for c in calls) / len(calls)
                st.metric("Avg Duration", f"{int(avg_dur)}s")
            with col_d:
                emergency = len([c for c in calls if c['call_type'] == 'emergency'])
                st.metric("Emergency Calls", emergency)
            
            st.markdown("---")
            
            # Display calls table
            st.subheader("📋 Call History")
            
            display_df = df[[
                'caller_phone', 'call_type', 'status', 
                'duration', 'sentiment', 'created_at'
            ]].copy()
            
            display_df.columns = [
                'Phone Number', 'Type', 'Status', 
                'Duration (s)', 'Sentiment', 'Date/Time'
            ]
            
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )
            
            # Detailed view
            st.markdown("---")
            st.subheader("🔍 Detailed Call View")
            
            selected_call = st.selectbox(
                "Select a call to view details",
                options=range(len(calls)),
                format_func=lambda i: f"{calls[i]['caller_phone']} - {calls[i]['created_at']}"
            )
            
            if selected_call is not None:
                call = calls[selected_call]
                
                col_detail1, col_detail2 = st.columns(2)
                
                with col_detail1:
                    st.markdown("**Call Information**")
                    st.write(f"**Call ID:** {call['call_id']}")
                    st.write(f"**Phone:** {call['caller_phone']}")
                    st.write(f"**Type:** {call['call_type'] or 'N/A'}")
                    st.write(f"**Status:** {call['status']}")
                    st.write(f"**Duration:** {call['duration'] or 0}s")
                
                with col_detail2:
                    st.markdown("**Analysis**")
                    st.write(f"**Sentiment:** {call['sentiment'] or 'N/A'}")
                    created = datetime.fromisoformat(call['created_at'].replace('Z', '+00:00'))
                    st.write(f"**Date:** {created.strftime('%B %d, %Y')}")
                    st.write(f"**Time:** {created.strftime('%I:%M %p')}")
                
                if call['summary']:
                    st.markdown("**Summary**")
                    st.info(call['summary'])
                
                if call['transcript']:
                    with st.expander("📝 View Full Transcript"):
                        st.text_area("Transcript", call['transcript'], height=300, disabled=True)
        else:
            st.info("No calls found matching your filters.")
    else:
        st.error(f"Error fetching calls: {response.status_code}")

except Exception as e:
    st.error(f"Error: {str(e)}")
    st.info("Make sure the backend server is running!")