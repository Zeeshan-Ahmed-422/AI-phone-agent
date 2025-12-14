#!/usr/bin/env python3
"""
Quick client setup script
Run this to set up a new client in under 30 minutes
"""

import httpx
import asyncio
from typing import Optional

API_BASE_URL = "http://localhost:8000"

async def setup_client():
    """Interactive client setup"""
    
    print("=" * 60)
    print("🤖 AI PHONE AGENT - CLIENT SETUP")
    print("=" * 60)
    print()
    
    # Collect information
    print("📋 Enter client information:")
    print()
    
    business_name = input("Business name: ").strip()
    phone_number = input("Phone number (e.g., +33123456789): ").strip()
    
    print("\nLanguage options:")
    print("1. French (fr-FR) - Default")
    print("2. English (en-US)")
    language_choice = input("Select language [1]: ").strip() or "1"
    language = "fr-FR" if language_choice == "1" else "en-US"
    
    print("\nVoice options:")
    print("1. alloy - Neutral (Default)")
    print("2. echo - Male")
    print("3. shimmer - Female")
    voice_choice = input("Select voice [1]: ").strip() or "1"
    voices = {"1": "alloy", "2": "echo", "3": "shimmer"}
    voice = voices.get(voice_choice, "alloy")
    
    emergency_contact = input("\nEmergency contact number (optional): ").strip()
    calendar_link = input("Calendar link (optional): ").strip()
    
    print("\nBusiness information (describe services, hours, etc.):")
    print("(Press Enter twice when done)")
    business_info_lines = []
    while True:
        line = input()
        if line == "" and business_info_lines and business_info_lines[-1] == "":
            break
        business_info_lines.append(line)
    business_info = "\n".join(business_info_lines[:-1]).strip()
    
    print("\n" + "=" * 60)
    print("📝 REVIEW YOUR INFORMATION")
    print("=" * 60)
    print(f"Business: {business_name}")
    print(f"Phone: {phone_number}")
    print(f"Language: {language}")
    print(f"Voice: {voice}")
    print(f"Emergency contact: {emergency_contact or 'None'}")
    print(f"Calendar: {calendar_link or 'None'}")
    print(f"Business info: {business_info[:100]}..." if len(business_info) > 100 else f"Business info: {business_info}")
    print("=" * 60)
    
    confirm = input("\nCreate this client? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("❌ Setup cancelled")
        return
    
    # Create client
    print("\n🚀 Creating client...")
    
    client_data = {
        "business_name": business_name,
        "phone_number": phone_number,
        "language": language,
        "voice": voice,
        "emergency_contact": emergency_contact or None,
        "calendar_link": calendar_link or None,
        "business_info": business_info or None
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{API_BASE_URL}/admin/clients",
                json=client_data,
                timeout=60.0
            )
            response.raise_for_status()
            result = response.json()
        
        print("\n✅ Client created successfully!")
        print("=" * 60)
        print(f"Client ID: {result['id']}")
        print(f"Phone Number: {result['phone_number']}")
        print(f"Status: Active")
        print("=" * 60)
        print("\n🎉 Setup complete! Your AI agent is ready to receive calls.")
        
    except Exception as e:
        print(f"\n❌ Error creating client: {e}")
        print("\nMake sure:")
        print("1. The FastAPI server is running (python -m app.main)")
        print("2. All environment variables are configured (.env file)")
        print("3. VAPI API key is valid")

if __name__ == "__main__":
    asyncio.run(setup_client())