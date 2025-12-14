import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="Appointments", page_icon="📅", layout="wide")

st.title("📅 Appointments")

# Tabs
tab1, tab2 = st.tabs(["📋 View Appointments", "➕ Create New"])

with tab1:
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "scheduled", "confirmed", "cancelled", "completed"]
        )
    
    with col2:
        limit = st.number_input("Number to display", min_value=10, max_value=100, value=50)
    
    with col3:
        st.write("")
        st.write("")
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    # Fetch appointments
    try:
        params = {"limit": limit}
        if status_filter != "All":
            params["status"] = status_filter
        
        response = requests.get(f"{BACKEND_URL}/api/appointments/", params=params)
        
        if response.status_code == 200:
            appointments = response.json()
            
            if appointments:
                # Summary metrics
                st.subheader("📊 Summary")
                col_a, col_b, col_c, col_d = st.columns(4)
                
                with col_a:
                    st.metric("Total", len(appointments))
                with col_b:
                    scheduled = len([a for a in appointments if a['status'] == 'scheduled'])
                    st.metric("Scheduled", scheduled)
                with col_c:
                    confirmed = len([a for a in appointments if a['status'] == 'confirmed'])
                    st.metric("Confirmed", confirmed)
                with col_d:
                    cancelled = len([a for a in appointments if a['status'] == 'cancelled'])
                    st.metric("Cancelled", cancelled)
                
                st.markdown("---")
                
                # Display appointments
                for apt in appointments:
                    apt_date = datetime.fromisoformat(apt['appointment_date'].replace('Z', '+00:00'))
                    
                    status_emoji = {
                        "scheduled": "🟡",
                        "confirmed": "🟢",
                        "cancelled": "🔴",
                        "completed": "✅"
                    }.get(apt['status'], "⚪")
                    
                    with st.expander(f"{status_emoji} {apt['customer_name']} - {apt_date.strftime('%b %d, %Y at %I:%M %p')}"):
                        col_info1, col_info2 = st.columns(2)
                        
                        with col_info1:
                            st.write(f"**Name:** {apt['customer_name']}")
                            st.write(f"**Phone:** {apt['customer_phone']}")
                            if apt['customer_email']:
                                st.write(f"**Email:** {apt['customer_email']}")
                            st.write(f"**Service:** {apt['service_type'] or 'N/A'}")
                        
                        with col_info2:
                            st.write(f"**Status:** {apt['status']}")
                            st.write(f"**Date:** {apt_date.strftime('%B %d, %Y')}")
                            st.write(f"**Time:** {apt_date.strftime('%I:%M %p')}")
                            created = datetime.fromisoformat(apt['created_at'].replace('Z', '+00:00'))
                            st.write(f"**Booked:** {created.strftime('%b %d, %Y')}")
                        
                        if apt['notes']:
                            st.markdown("**Notes:**")
                            st.info(apt['notes'])
                        
                        # Actions
                        col_act1, col_act2, col_act3 = st.columns(3)
                        
                        with col_act1:
                            if st.button("✅ Confirm", key=f"confirm_{apt['id']}", use_container_width=True):
                                update_response = requests.patch(
                                    f"{BACKEND_URL}/api/appointments/{apt['id']}",
                                    json={"status": "confirmed"}
                                )
                                if update_response.status_code == 200:
                                    st.success("Confirmed!")
                                    st.rerun()
                        
                        with col_act2:
                            if st.button("✅ Complete", key=f"complete_{apt['id']}", use_container_width=True):
                                update_response = requests.patch(
                                    f"{BACKEND_URL}/api/appointments/{apt['id']}",
                                    json={"status": "completed"}
                                )
                                if update_response.status_code == 200:
                                    st.success("Marked as completed!")
                                    st.rerun()
                        
                        with col_act3:
                            if st.button("❌ Cancel", key=f"cancel_{apt['id']}", use_container_width=True):
                                cancel_response = requests.delete(
                                    f"{BACKEND_URL}/api/appointments/{apt['id']}"
                                )
                                if cancel_response.status_code == 200:
                                    st.success("Cancelled!")
                                    st.rerun()
            else:
                st.info("No appointments found.")
        else:
            st.error(f"Error fetching appointments: {response.status_code}")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")

with tab2:
    st.subheader("Create New Appointment")
    
    with st.form("new_appointment"):
        col_form1, col_form2 = st.columns(2)
        
        with col_form1:
            customer_name = st.text_input("Customer Name *", placeholder="John Doe")
            customer_phone = st.text_input("Phone Number *", placeholder="+1234567890")
            customer_email = st.text_input("Email (optional)", placeholder="john@example.com")
        
        with col_form2:
            appointment_date = st.date_input("Appointment Date *")
            appointment_time = st.time_input("Appointment Time *")
            service_type = st.text_input("Service Type", placeholder="Consultation")
        
        notes = st.text_area("Notes (optional)", placeholder="Any additional information...")
        
        submitted = st.form_submit_button("Create Appointment", use_container_width=True)
        
        if submitted:
            if not customer_name or not customer_phone or not appointment_date or not appointment_time:
                st.error("Please fill in all required fields (marked with *)")
            else:
                # Combine date and time
                apt_datetime = datetime.combine(appointment_date, appointment_time)
                
                payload = {
                    "customer_name": customer_name,
                    "customer_phone": customer_phone,
                    "customer_email": customer_email if customer_email else None,
                    "appointment_date": apt_datetime.isoformat(),
                    "service_type": service_type if service_type else None,
                    "notes": notes if notes else None
                }
                
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/api/appointments/",
                        json=payload
                    )
                    
                    if response.status_code == 200:
                        st.success("✅ Appointment created successfully!")
                        st.balloons()
                        st.info("The customer will receive a confirmation SMS.")
                    else:
                        st.error(f"Error creating appointment: {response.text}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")