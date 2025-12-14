# 🤖 AI Phone Agent System

A production-ready AI phone agent system with call handling, appointment booking, and real-time transcription.

## ✨ Features

- 📞 **AI-Powered Phone Calls** - Natural language conversations using VAPI + OpenAI
- 📅 **Appointment Booking** - Automatic scheduling with calendar integration
- 🚨 **Emergency Detection** - Smart call routing for urgent matters
- 📊 **Call Analytics** - Detailed logs, transcripts, and sentiment analysis
- 💬 **SMS Notifications** - Automated confirmations via Twilio
- 📈 **Dashboard** - Real-time monitoring with Streamlit

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- VAPI account
- Twilio account
- OpenAI API key

### Installation

1. **Clone the repository**
```bash
git clone <your-repo>
cd ai-phone-agent
```

2. **Set up Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **Set up Frontend**
```bash
cd ../frontend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

4. **Configure Environment Variables**

Create `.env` file in `backend/` folder:

```env
# VAPI
VAPI_API_KEY=your_vapi_key_here

# OpenAI
OPENAI_API_KEY=your_openai_key_here

# Twilio
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_PHONE_NUMBER=+1234567890

# Business Settings
BUSINESS_NAME=Your Business Name
BUSINESS_HOURS=9 AM - 5 PM, Monday to Friday
EMERGENCY_CONTACT=+1234567890

# Backend URL
BACKEND_URL=http://localhost:8000
```

Create `.env` file in `frontend/` folder:

```env
BACKEND_URL=http://localhost:8000
```

5. **Run the Backend**
```bash
cd backend
uvicorn app.main:app --reload
```

6. **Run the Frontend (in a new terminal)**
```bash
cd frontend
streamlit run app.py
```

7. **Initial Setup**

Visit `http://localhost:8501` and click "Run Setup" to create your VAPI assistant.

## 📖 Usage

### Making Test Calls

1. Call your Twilio phone number
2. The AI agent will answer and assist
3. View call logs in the dashboard

### Booking Appointments

Callers can say things like:
- "I'd like to book an appointment"
- "Can I schedule a visit for next Tuesday at 2 PM?"

The system will:
1. Collect customer details
2. Create a calendar event
3. Send confirmation SMS
4. Log everything in the dashboard

### Emergency Calls

If a caller mentions "emergency" or "urgent", the system will:
1. Detect the urgency
2. Offer to transfer to your emergency contact
3. Log the call with high priority

## 🏗️ Architecture

```
ai-phone-agent/
├── backend/           # FastAPI server
│   ├── app/
│   │   ├── main.py           # Entry point
│   │   ├── config.py         # Configuration
│   │   ├── models.py         # Database models
│   │   ├── routes/           # API endpoints
│   │   └── services/         # Business logic
│   └── requirements.txt
│
└── frontend/          # Streamlit dashboard
    ├── app.py                # Main dashboard
    ├── pages/                # Additional pages
    └── requirements.txt
```

## 🔧 Customization

### Changing the AI Prompt

Edit `backend/app/services/vapi_service.py`:

```python
"systemPrompt": f"""Your custom prompt here..."""
```

### Adding New Call Types

1. Update the prompt in `vapi_service.py`
2. Add handling in `backend/app/routes/calls.py`
3. Update dashboard filters

### Calendar Integration

Add Google Calendar credentials:

```bash
# Download credentials.json from Google Cloud Console
# Place in backend/
GOOGLE_CALENDAR_CREDENTIALS=credentials.json
```

## 📊 API Endpoints

### Calls
- `GET /api/calls/` - List all calls
- `GET /api/calls/{call_id}` - Get specific call
- `GET /api/calls/stats/summary` - Get statistics
- `POST /api/calls/webhook` - VAPI webhook (internal)

### Appointments
- `GET /api/appointments/` - List appointments
- `POST /api/appointments/` - Create appointment
- `PATCH /api/appointments/{id}` - Update appointment
- `DELETE /api/appointments/{id}` - Cancel appointment

### Settings
- `GET /api/settings/` - Get all settings
- `POST /api/settings/` - Update setting

## 🐛 Troubleshooting

### Backend won't start
- Check that all API keys are set in `.env`
- Ensure port 8000 is available
- Run: `pip install -r requirements.txt`

### VAPI setup fails
- Verify VAPI API key
- Check Twilio credentials
- Ensure phone number is verified in Twilio

### No calls appearing
- Check VAPI webhook is pointing to your backend
- Verify backend is publicly accessible (use ngrok for local testing)
- Check backend logs for errors

## 🔐 Security Notes

- Never commit `.env` files
- Use environment variables in production
- Enable HTTPS for webhooks
- Restrict CORS in production

## 📝 License

MIT License - feel free to use in your projects!

## 🤝 Support

Need help? Check:
- [VAPI Documentation](https://docs.vapi.ai)
- [Twilio Documentation](https://www.twilio.com/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com)