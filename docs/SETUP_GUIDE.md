# 🚀 Complete Setup Guide

## Step 1: Get API Keys

### VAPI API Key
1. Go to [vapi.ai](https://vapi.ai)
2. Sign up / Log in
3. Navigate to Dashboard → API Keys
4. Create new key
5. Copy the key (starts with `vapi_`)

### OpenAI API Key
1. Go to [platform.openai.com](https://platform.openai.com)
2. Sign up / Log in
3. Navigate to API Keys
4. Create new secret key
5. Copy the key (starts with `sk-`)

### Twilio Credentials
1. Go to [twilio.com](https://twilio.com)
2. Sign up / Log in
3. Go to Console Dashboard
4. Copy:
   - Account SID
   - Auth Token
5. Buy a phone number:
   - Phone Numbers → Buy a Number
   - Choose a number with Voice capability
   - Copy the phone number (format: +1234567890)

### Optional: Google Calendar
1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create a new project
3. Enable Google Calendar API
4. Create Service Account
5. Download credentials JSON file
6. Place in `backend/` folder

## Step 2: Environment Setup

### Backend .env
Create `backend/.env`:

```env
# VAPI (Required)
VAPI_API_KEY=vapi_xxxxxxxxxxxxx

# OpenAI (Required)
OPENAI_API_KEY=sk-xxxxxxxxxxxxx

# Twilio (Required)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxx
TWILIO_PHONE_NUMBER=+1234567890

# Business Settings
BUSINESS_NAME=Your Business Name
BUSINESS_HOURS=9 AM - 5 PM, Monday to Friday
EMERGENCY_CONTACT=+1234567890

# Optional
GOOGLE_CALENDAR_CREDENTIALS=credentials.json

# System
BACKEND_URL=http://localhost:8000
DATABASE_URL=sqlite:///./phone_agent.db
```

### Frontend .env
Create `frontend/.env`:

```env
BACKEND_URL=http://localhost:8000
```

## Step 3: Install Dependencies

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend
```bash
cd frontend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Step 4: Run the System

### Terminal 1 - Backend
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

### Terminal 2 - Frontend
```bash
cd frontend
source venv/bin/activate
streamlit run app.py
```

You should see:
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

## Step 5: Initial Setup

1. Open `http://localhost:8501` in browser
2. Click "Run Setup" in the dashboard
3. Wait for VAPI assistant creation
4. Verify phone number is linked

## Step 6: Test Your System

### Test Call
1. Call your Twilio phone number
2. The AI should answer
3. Try saying: "I'd like to book an appointment"
4. Check the dashboard for the call log

### Test Emergency
1. Call again
2. Say: "This is an emergency"
3. System should offer to transfer

### Test FAQ
1. Call again
2. Ask: "What are your business hours?"
3. AI should respond with your configured hours

## Step 7: Expose for Production (Optional)

For VAPI webhooks to work from the internet:

### Option 1: ngrok (Development)
```bash
ngrok http 8000
```

Copy the HTTPS URL and update VAPI webhook URL.

### Option 2: Deploy (Production)

**Backend Options:**
- Railway.app
- Render.com
- AWS/GCP/Azure
- DigitalOcean

**Frontend Options:**
- Streamlit Cloud
- Heroku
- Vercel (need to adapt for Next.js)

## Troubleshooting

### "Cannot connect to backend"
- Ensure backend is running on port 8000
- Check firewall settings
- Verify BACKEND_URL in frontend .env

### "VAPI setup failed"
- Verify all API keys are correct
- Check Twilio phone number format (+1234567890)
- Ensure Twilio account has credit

### "No calls appearing"
- Check VAPI webhook URL points to your backend
- Use ngrok for local testing
- Check backend logs: `uvicorn app.main:app --log-level debug`

### "SMS not sending"
- Verify Twilio credentials
- Check Twilio account status
- Ensure phone numbers are in E.164 format

## Next Steps

- Customize the AI prompt in `backend/app/services/vapi_service.py`
- Add more call types
- Integrate with your CRM
- Set up monitoring and alerts
- Add authentication to dashboard