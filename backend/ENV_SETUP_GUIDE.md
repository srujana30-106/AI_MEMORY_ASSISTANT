# 🔧 Environment Variables Setup Guide

## Required Values for Email Verification

You need to add these values to your `backend/.env` file for email verification to work.

### Step 1: Create or Edit `backend/.env` file

If you don't have a `.env` file, create one in the `backend` folder.

### Step 2: Add Email Configuration

Add these lines to your `backend/.env` file:

```env
# Email Configuration (REQUIRED for email verification)
EMAIL_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-16-character-app-password
FROM_EMAIL=your-email@gmail.com

# Frontend URL (for verification links)
FRONTEND_URL=http://localhost:3000
```

### Step 3: Replace Placeholder Values

**Replace these placeholders with your actual values:**

1. **`your-email@gmail.com`** → Your actual Gmail address
   - Example: `SMTP_USERNAME=john.doe@gmail.com`
   - Example: `FROM_EMAIL=john.doe@gmail.com`

2. **`your-16-character-app-password`** → Your Gmail App Password
   - Get it from: https://myaccount.google.com/apppasswords
   - It looks like: `abcd efgh ijkl mnop`
   - Remove spaces: `SMTP_PASSWORD=abcdefghijklmnop`

3. **`http://localhost:3000`** → Your frontend URL
   - For local development: `FRONTEND_URL=http://localhost:3000`
   - For production: `FRONTEND_URL=https://yourdomain.com`

### Example Complete `.env` File

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/memory_assistant

# OpenAI (REQUIRED)
OPENAI_API_KEY=sk-your-actual-openai-key-here

# Email Configuration (REQUIRED for email verification)
EMAIL_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=john.doe@gmail.com
SMTP_PASSWORD=abcdefghijklmnop
FROM_EMAIL=john.doe@gmail.com

# Frontend URL
FRONTEND_URL=http://localhost:3000

# Other settings (optional)
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

## How to Get Gmail App Password

1. **Enable 2-Step Verification:**
   - Go to: https://myaccount.google.com/security
   - Click "2-Step Verification"
   - Follow the setup process

2. **Create App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and your device
   - Click "Generate"
   - Copy the 16-character password

3. **Use in .env:**
   - Paste it in `SMTP_PASSWORD` (remove spaces)

## Testing

After adding the values:

1. **Restart your backend server:**
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Check backend logs** - You should see:
   ```
   Email Service initialized - Enabled: True
   SMTP Server: smtp.gmail.com:587
   From Email: your-email@gmail.com
   ```

3. **Try signing up** - Check logs for:
   - `[SUCCESS] Verification email sent to...` ✅
   - `[EMAIL ERROR] ...` ❌ (check error message)

## Important Notes

- ⚠️ **Never commit `.env` file to git** (it's already in `.gitignore`)
- ✅ Use **App Password**, not your regular Gmail password
- ✅ Make sure `EMAIL_ENABLED=true` (not `false` or missing)
- ✅ Restart backend after changing `.env`

## If Email Still Doesn't Work

1. Check backend console logs for error messages
2. Verify all values are correct (no typos)
3. Make sure 2-Step Verification is enabled
4. Check spam/junk folder
5. See `EMAIL_TROUBLESHOOTING.md` for more help

