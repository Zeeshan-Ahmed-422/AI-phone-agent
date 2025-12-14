# 🔑 API Keys Setup Guide

This guide walks you through getting all the API keys you need.

## 1. VAPI (Required)

VAPI powers the AI voice agent.

### Steps:
1. Go to https://vapi.ai
2. Click "Sign Up" (or "Log In" if you have an account)
3. Complete registration
4. Navigate to **Dashboard** → **API Keys**
5. Click **"Create New Key"**
6. Copy the key (format: `vapi_xxxxxxxxxxxxx`)

### Cost:
- Free tier: $10 credit
- Pay-as-you-go: ~$0.10-0.15 per minute of call

### In your .env:
```env
VAPI_API_KEY=vapi_xxxxxxxxxxxxx
```

---

## 2. OpenAI (Required)

OpenAI provides the intelligence for call analysis and summaries.

### Steps:
1. Go to https://platform.openai.com
2. Sign up or log in
3. Click your profile → **"View API Keys"**
4. Click **"Create new secret key"**
5. Name it "Phone Agent"
6. Copy the key (format: `sk-xxxxxxxxxxxxx`)
7. **Important:** Save it now - you won't see it again!

### Cost:
- GPT-4 Turbo: ~$0.01-0.03 per call
- Add $5-10 credit to start

### In your .env:
```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
OPENAI_MODEL=gpt-4-turbo-preview
```

---

## 3. Twilio (Required)

Twilio provides phone numbers and SMS.

### Steps:
1. Go to https://twilio.com
2. Sign up (you'll need to verify your email and phone)
3. Complete the onboarding wizard
4. Go to **Console Dashboard**
5. Copy these three values:
   - **Account SID** (starts with AC)
   - **Auth Token** (click "show" to reveal)
6. Buy a phone number:
   - Go to **Phone Numbers** → **Buy a Number**
   - Choose your country
   - Check **"Voice"** capability
   - Buy the number
   - Copy the number (format: +1234567890)

### Cost:
- Phone number: ~$1/month
- Calls: ~$0.0085 per minute
- SMS: ~$0.0075 per message
- Add $20 credit to start

### In your .env:
```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxx
TWILIO_PHONE_NUMBER=+1234567890
```

---

## 4. Google Calendar (Optional)

For automatic calendar integration.

### Steps:
1. Go to https://console.cloud.google.com
2. Create a new project:
   - Click "Select a project" → "New Project"
   - Name it "Phone Agent"
3. Enable Google Calendar API:
   - Go to **APIs & Services** → **Library**
   - Search "Google Calendar API"
   - Click **Enable**
4. Create Service Account:
   - Go to **APIs & Services** → **Credentials**
   - Click **Create Credentials** → **Service Account**
   - Name it "phone-agent"
   - Grant role: "Editor"
5. Download credentials:
   - Click on the service account email
   - Go to **Keys** tab
   - **Add Key** → **Create New Key** → **JSON**
   - Save the file as `credentials.json`
6. Place `credentials.json` in your `backend/` folder

### Cost:
- Free (within limits)

### In your .env:
```env
GOOGLE_CALENDAR_CREDENTIALS=credentials.json
```

---

## 5. Supabase (Optional)

For cloud database instead of SQLite.

### Steps:
1. Go to https://supabase.com
2. Sign up or log in
3. Click **"New Project"**
4. Name it "phone-agent"
5. Set a database password (save it!)
6. Wait for project to be created (~2 minutes)
7. Go to **Settings** → **API**
8. Copy:
   - **Project URL**
   - **anon/public key**

### Cost:
- Free tier: Up to 500MB database
- Pro: $25/month

### In your .env:
```env
SUPABASE_URL=https://xxxxxxxxxxxxx.supabase.co
SUPABASE_KEY=xxxxxxxxxxxxx
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.xxxxxxxxxxxxx.supabase.co:5432/postgres
```

---

## Summary Checklist

Before you start, make sure you have:

- [ ] VAPI API Key
- [ ] OpenAI API Key
- [ ] Twilio Account SID
- [ ] Twilio Auth Token
- [ ] Twilio Phone Number
- [ ] (Optional) Google Calendar credentials
- [ ] (Optional) Supabase credentials

## Estimated Monthly Cost

For ~100 calls/month:

| Service | Cost |
|---------|------|
| VAPI | $10-15 |
| OpenAI | $3-5 |
| Twilio | $1 + $1-2 (usage) |
| **Total** | **~$15-25/month** |

## Security Tips

✅ **DO:**
- Keep API keys in `.env` file
- Add `.env` to `.gitignore`
- Use environment variables in production
- Rotate keys regularly

❌ **DON'T:**
- Commit `.env` to git
- Share API keys
- Use production keys in testing
- Hardcode keys in code

## Troubleshooting

### "Invalid API Key"
- Double-check you copied the entire key
- Ensure no extra spaces
- Verify the key hasn't been revoked

### "Twilio authentication failed"
- Verify Account SID starts with AC
- Check Auth Token is correct
- Ensure account has credit

### "Phone number not found"
- Verify number format: +1234567890
- Check number is purchased in Twilio
- Ensure number has Voice capability

Need more help? Check `docs/SETUP.md` for detailed troubleshooting.