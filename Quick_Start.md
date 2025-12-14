# ⚡ Quick Start - 5 Minutes to Running

## 1. Get Your API Keys (3 minutes)

### VAPI
- Visit: https://vapi.ai → Sign up → Get API Key
- Format: `vapi_xxxxx`

### OpenAI
- Visit: https://platform.openai.com/api-keys → Create key
- Format: `sk-xxxxx`

### Twilio
- Visit: https://twilio.com → Console → Get SID, Token, and buy a phone number
- Format: `AC xxxxx`, `xxxxx`, `+1234567890`

## 2. Setup (1 minute)

```bash
# Clone and navigate
cd ai-phone-agent

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your API keys

# Frontend setup (new terminal)
cd frontend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## 3. Run (1 minute)

### Terminal 1 - Backend
```bash
cd backend
uvicorn app.main:app --reload
```

### Terminal 2 - Frontend
```bash
cd frontend
streamlit run app.py
```

## 4. Initialize

1. Open: http://localhost:8501
2. Click "Run Setup" button
3. Wait 10 seconds

## 5. Test

Call your Twilio phone number! 🎉

---

## What Happens Next?

✅ AI answers the call  
✅ Detects if it's emergency/appointment/FAQ  
✅ Books appointments automatically  
✅ Sends SMS confirmations  
✅ Logs everything in dashboard  

## Customize Your Agent

Edit `backend/app/services/vapi_service.py`:

```python
"systemPrompt": f"""You are [YOUR CUSTOM PROMPT]"""
```

Restart backend and run setup again.

---

## Need Help?

- Check `docs/SETUP.md` for detailed guide
- Read `README.md` for full documentation
- Common issues: All API keys must be valid and have credit