#!/usr/bin/env python3
"""
20-MINUTE CLIENT DUPLICATION SCRIPT
Duplicate an existing client setup for a new business
"""

import httpx
import asyncio
import sys

API_BASE_URL = "http://localhost:8000"

async def duplicate_client():
    """Duplicate an existing client"""
    
    print("=" * 60)
    print("⚡ FAST CLIENT DUPLICATION (20 Minutes)")
    print("=" * 60)
    print()
    
    # Get existing clients
    print("📋 Fetching existing clients...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{API_BASE_URL}/admin/clients")
            response.raise_for_status()
            clients = response.json()
    except Exception as e:
        print(f"❌ Error fetching clients: {e}")
        sys.exit(1)
    
    if not clients:
        print("❌ No existing clients found. Create one first using setup_client.py")
        sys.exit(1)
    
    # Display clients
    print("\n📋 Existing clients:")
    print()
    for idx, c in enumerate(clients, 1):
        print(f"{idx}. {c['business_name']} ({c['phone_number']})")
    print()
    
    # Select template
    while True:
        try:
            choice = int(input("Select client to duplicate (number): "))
            if 1 <= choice <= len(clients):
                template = clients[choice - 1]
                break
            else:
                print("Invalid choice. Try again.")
        except ValueError:
            print("Please enter a number.")
    
    print(f"\n✅ Selected: {template['business_name']}")
    print("\n📝 Enter NEW client information:")
    print("(Press Enter to keep template value)")
    print()
    
    # Collect only changed information
    business_name = input(f"Business name [{template['business_name']}]: ").strip()
    business_name = business_name or template['business_name']
    
    phone_number = input(f"Phone number [{template['phone_number']}]: ").strip()
    phone_number = phone_number or template['phone_number']
    
    emergency_contact = input(f"Emergency contact [{template.get('emergency_contact', 'None')}]: ").strip()
    emergency_contact = emergency_contact or template.get('emergency_contact')
    
    calendar_link = input(f"Calendar link [{template.get('calendar_link', 'None')}]: ").strip()
    calendar_link = calendar_link or template.get('calendar_link')
    
    print("\nUpdate business information? (y/n) [n]: ", end="")
    update_info = input().strip().lower()
    
    if update_info == 'y':
        print("\nEnter new business information:")
        print("(Press Enter twice when done)")
        business_info_lines = []
        while True:
            line = input()
            if line == "" and business_info_lines and business_info_lines[-1] == "":
                break
            business_info_lines.append(line)
        business_info = "\n".join(business_info_lines[:-1]).strip()
    else:
        business_info = template.get('business_info')
    
    # Create new client
    print("\n" + "=" * 60)
    print("📝 NEW CLIENT")
    print("=" * 60)
    print(f"Business: {business_name}")
    print(f"Phone: {phone_number}")
    print(f"Language: {template['language']}")
    print(f"Voice: {template['voice']}")
    print(f"Emergency: {emergency_contact or 'None'}")
    print(f"Calendar: {calendar_link or 'None'}")
    print("=" * 60)
    
    confirm = input("\nCreate this client? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("❌ Duplication cancelled")
        return
    
    print("\n⚡ Creating client (this will take ~5 minutes)...")
    
    client_data = {
        "business_name": business_name,
        "phone_number": phone_number,
        "language": template['language'],
        "voice": template['voice'],
        "emergency_contact": emergency_contact or None,
        "calendar_link": calendar_link or None,
        "business_info": business_info or None
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{API_BASE_URL}/admin/clients",
                json=client_data,
                timeout=120.0
            )
            response.raise_for_status()
            result = response.json()
        
        print("\n✅ Client duplicated successfully!")
        print("=" * 60)
        print(f"Client ID: {result['id']}")
        print(f"Phone Number: {result['phone_number']}")
        print(f"Status: Active")
        print("=" * 60)
        print("\n🎉 Done! Your AI agent is ready.")
        print(f"⏱️  Total time: ~20 minutes")
        
    except Exception as e:
        print(f"\n❌ Error creating client: {e}")

if __name__ == "__main__":
    asyncio.run(duplicate_client())