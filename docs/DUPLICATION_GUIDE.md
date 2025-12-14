# ⚡ 20-Minute Client Duplication Guide

This guide shows how to set up a new client in **under 30 minutes** after your first client is configured.

## 🎯 Goal

Take an existing, working AI agent and duplicate it for a new business with minimal effort.

## ⏱️ Time Breakdown

| Step | Time | Task |
|------|------|------|
| 1 | 5 min | Collect client info |
| 2 | 2 min | Run duplication script |
| 3 | 10 min | VAPI setup (automated) |
| 4 | 3 min | Test the agent |
| **Total** | **20 min** | ✅ Done! |

## 📋 What You Need

- ✅ One working client already set up
- ✅ New client's information:
  - Business name
  - Phone number (Twilio)
  - Emergency contact number
  - Calendar link (optional)
  - Brief business description

## 🚀 Step-by-Step Process

### Step 1: Collect Information (5 minutes)

Create a simple form or checklist:

```
NEW CLIENT INFORMATION
━━━━━━━━━━━━━━━━━━━━
Business Name: _________________
Phone Number: +________________
Emergency Contact: +____________
Calendar Link: _________________
Services Offered: ______________
Business Hours: ________________
Special Instructions: __________
```

### Step 2: Run Duplication Script (2 minutes)

```bash
cd scripts
python duplicate_client.py
```

**What happens:**
1. Script shows existing clients
2. Select template client (the one to copy)
3. Enter ONLY what's different for new client
4. Script creates everything automatically

**Example interaction:**

```bash
📋 Existing clients:
1. Jean's Plumbing (+33123456789)
2. Marie's Electric (+33987654321)

Select client to duplicate: 1

✅ Selected: Jean's Plumbing

Enter NEW client information:
Business name [Jean's Plumbing]: Pierre's Plumbing
Phone number [+33123456789]: +33111222333
Emergency contact [+33999888777]: +33444555666
Calendar link [...]: https://cal.com/pierre
Update business information? (y/n): n

Creating client...
✅ Done in 5 minutes!
```

### Step 3: Verify Setup (3 minutes)

The script automatically:
- ✅ Creates VAPI assistant
- ✅ Configures phone number
- ✅ Sets up system prompt
- ✅ Enables all functions
- ✅ Stores in database

Check the output:
```
✅ Client created successfully!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Client ID: abc-123-xyz
Phone Number: +33111222333
Status: Active
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step 4: Test the Agent (10 minutes)

#### Quick Test Call

Call the new number and test:

**Test 1: Basic Greeting**
```
You: "Bonjour"
Agent: "Bonjour! Vous êtes chez Pierre's Plumbing. Comment puis-je vous aider?"
✅ Pass
```

**Test 2: Appointment Booking**
```
You: "Je voudrais prendre rendez-vous"
Agent: "Bien sûr! Quel jour vous conviendrait?"
You: "Demain à 14h"
Agent: *Books appointment* "C'est confirmé!"
✅ Pass
```

**Test 3: Emergency Detection**
```
You: "J'ai une fuite d'eau urgente!"
Agent: "Je vous transfère immédiatement!"
*Call transfers to emergency number*
✅ Pass
```

**Test 4: FAQ**
```
You: "Quels sont vos tarifs?"
Agent: "Nos tarifs dépendent du service..."
✅ Pass
```

### Step 5: Monitor First Real Calls (ongoing)

Check the dashboard:
```bash
curl http://localhost:8000/admin/clients/CLIENT_ID/calls
```

Or check Supabase:
```sql
SELECT * FROM call_logs 
WHERE client_id = 'CLIENT_ID' 
ORDER BY created_at DESC 
LIMIT 10;
```

## 🔄 Batch Duplication

Setting up **5 clients**? Use the batch script:

```bash
cd scripts
python batch_duplicate.py --input clients.csv
```

**clients.csv:**
```csv
business_name,phone_number,emergency_contact,calendar_link
Pierre Plumbing,+33111222333,+33444555666,https://cal.com/pierre
Marie Electric,+33222333444,+33555666777,https://cal.com/marie
Jean Heating,+33333444555,+33666777888,https://cal.com/jean
```

**Result:** All 5 clients set up in **1 hour total** (~12 min each)

## 💡 Pro Tips

### Tip 1: Prepare Templates
Create 2-3 template clients for different business types:
- **Template A**: Emergency services (plumber, electrician)
- **Template B**: Appointment-only (general contractor)
- **Template C**: Quote-focused (painter, landscaper)

### Tip 2: Standardize Business Info
Use a template for business information:

```
[BUSINESS NAME] - [SERVICE TYPE]

Services:
- [Service 1]
- [Service 2]
- [Service 3]

Hours: [HOURS]
Coverage area: [AREA]
Emergency service: [YES/NO]

Pricing:
- [Service 1]: Starting at [PRICE]
- [Service 2]: Starting at [PRICE]
```

### Tip 3: Test Checklist
Keep a standard test checklist:

```
□ Call connects
□ Agent speaks correct language
□ Business name mentioned correctly
□ Appointment booking works
□ Emergency transfer works
□ SMS notifications sent
□ Call logged in database
□ Calendar integration working
```

### Tip 4: Bulk Phone Numbers
If setting up many clients:
1. Buy phone numbers in bulk from Twilio
2. Pre-configure them
3. Assign during duplication

## 📊 Metrics to Track

After each duplication:

| Metric | Target | Actual |
|--------|--------|--------|
| Setup time | < 30 min | _____ |
| Test calls passed | 4/4 | _____ |
| First real call success | Yes | _____ |
| Client satisfaction | Happy | _____ |

## 🐛 Common Issues

### Issue: "Phone number already in use"
**Solution:** Check if number is assigned to another client. Use a new number.

### Issue: "VAPI assistant creation failed"
**Solution:** 
1. Check VAPI API key
2. Verify account has available quota
3. Wait 1 minute and retry

### Issue: "Calendar integration not working"
**Solution:**
1. Verify calendar link is correct
2. Check if Cal.com API key is valid
3. Test calendar link manually

### Issue: "Agent speaks wrong language"
**Solution:** Update client configuration:
```bash
curl -X PATCH http://localhost:8000/admin/clients/CLIENT_ID \
  -H "Content-Type: application/json" \
  -d '{"language": "fr-FR"}'
```

## 🎯 Quality Checklist

Before delivering to client:

- [ ] Agent responds in correct language
- [ ] Business name correct
- [ ] Phone number working
- [ ] Emergency contact configured
- [ ] Calendar integration tested
- [ ] SMS notifications working
- [ ] 4 test calls completed successfully
- [ ] Call logs visible in dashboard
- [ ] Client trained on using system
- [ ] Documentation provided

## 📈 Scaling Up

### 10-20 Clients
- Use batch duplication
- Set up monitoring dashboard
- Create client support channel

### 20-50 Clients
- Automate more processes
- Hire VA for setup assistance
- Create video tutorials

### 50+ Clients
- Build web interface for self-service
- Implement white-label solution
- Consider dedicated support team

## 💰 Pricing Strategy

Based on 20-min setup time:

| Setup Type | Time | Your Cost | Client Price |
|-----------|------|-----------|--------------|
| Manual | 20 min | $10 | $199 |
| Batch (5+) | 12 min | $6 | $149/each |
| Self-service | 0 min | $0 | $99 (recurring) |

## ✅ Success Criteria

Duplication is successful when:
1. ✅ Client set up in < 30 minutes
2. ✅ All test calls pass
3. ✅ Client receives first SMS
4. ✅ No errors in logs
5. ✅ Client is happy

## 📞 Client Handoff

What to tell the new client:

```
🎉 Your AI phone agent is live!

Phone Number: [NUMBER]
Dashboard: [URL]
Support: [EMAIL]

Your agent can:
✅ Answer calls 24/7
✅ Book appointments
✅ Handle emergencies
✅ Send you summaries

Test it now by calling: [NUMBER]

Questions? Reply to this message!
```

---

**Next Steps:**
- Review [API Documentation](API_DOCS.md)
- Check [Setup Guide](SETUP_GUIDE.md) for troubleshooting
- Join our community for support

**Happy duplicating! ⚡**