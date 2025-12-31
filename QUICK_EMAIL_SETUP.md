# ⚡ Quick Email Setup

## What You Need to Replace

You need to add **6 values** to your `backend/.env` file for email verification to work.

### Create/Edit `backend/.env` File

Add these lines (replace the placeholder values):

```env
# Email Configuration - REPLACE THESE VALUES:
EMAIL_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=YOUR-EMAIL@gmail.com          ← Replace with your Gmail
SMTP_PASSWORD=YOUR-APP-PASSWORD             ← Replace with Gmail App Password
FROM_EMAIL=YOUR-EMAIL@gmail.com             ← Replace with your Gmail

# Frontend URL (usually fine as is for local development)
FRONTEND_URL=http://localhost:3000
```

## Quick Steps

### 1. Get Gmail App Password (5 minutes)

1. Go to: https://myaccount.google.com/security
2. Enable **2-Step Verification** (if not already enabled)
3. Go to: https://myaccount.google.com/apppasswords
4. Select "Mail" → "Other" → Type "Memory Assistant"
5. Click "Generate"
6. Copy the 16-character password (looks like: `abcd efgh ijkl mnop`)

### 2. Add to `.env` File

Open `backend/.env` and add:

```env
EMAIL_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-actual-email@gmail.com
SMTP_PASSWORD=abcdefghijklmnop
FROM_EMAIL=your-actual-email@gmail.com
FRONTEND_URL=http://localhost:3000
```

**Important:**
- Replace `your-actual-email@gmail.com` with your real Gmail
- Replace `abcdefghijklmnop` with your App Password (remove spaces)
- Make sure `EMAIL_ENABLED=true` (not `false`)

### 3. Restart Backend

After saving `.env`, restart your backend server:

```bash
# Stop current server (Ctrl+C)
# Then restart:
cd backend
uvicorn app.main:app --reload
```

### 4. Test

1. Try signing up with an email
2. Check backend console for: `[SUCCESS] Verification email sent to...`
3. Check your email inbox (and spam folder)

## Example Complete `.env` Section

```env
# Your existing settings...
OPENAI_API_KEY=sk-...

# Email settings (ADD THESE):
EMAIL_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=john.doe@gmail.com
SMTP_PASSWORD=abcd1234efgh5678
FROM_EMAIL=john.doe@gmail.com
FRONTEND_URL=http://localhost:3000
```

## Troubleshooting

**Not receiving emails?**
- ✅ Check spam/junk folder
- ✅ Verify `EMAIL_ENABLED=true`
- ✅ Check backend logs for errors
- ✅ Make sure you're using App Password, not regular password
- ✅ Restart backend after changing `.env`

**See `EMAIL_TROUBLESHOOTING.md` for more help!**

