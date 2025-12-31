# 🔧 Email Troubleshooting Guide

## Quick Setup Checklist

1. ✅ Add these to your `backend/.env` file:
```env
EMAIL_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
FROM_EMAIL=your-email@gmail.com
```

2. ✅ Restart your backend server after adding email config

3. ✅ Check backend logs for email sending status

## Common Issues & Solutions

### Issue 1: "Email sending failed" in logs

**Solution:**
- Check if `EMAIL_ENABLED=true` in `.env`
- Verify SMTP credentials are correct
- For Gmail, make sure you're using an **App Password**, not your regular password

### Issue 2: "Authentication failed" error

**Gmail Solution:**
1. Go to https://myaccount.google.com/
2. Enable **2-Step Verification** (required)
3. Go to https://myaccount.google.com/apppasswords
4. Create App Password for "Mail"
5. Use the 16-character password (no spaces) in `SMTP_PASSWORD`

**Other Providers:**
- Use your account password or app-specific password
- Some providers require enabling "Less secure app access" (not recommended)

### Issue 3: Email not received

**Check:**
1. **Spam/Junk folder** - Emails might be filtered
2. **Backend logs** - Look for `[SUCCESS]` or `[EMAIL ERROR]` messages
3. **Email address** - Make sure you entered the correct email
4. **SMTP credentials** - Verify username and password are correct

### Issue 4: Connection timeout

**Solutions:**
- Check firewall settings
- Try port 465 with SSL (requires code change)
- Verify SMTP server address is correct
- Check internet connection

## Testing Email

1. **Check backend console** when you click "Send Verification Link"
2. Look for these messages:
   - `[SUCCESS] Verification email sent to...` ✅
   - `[EMAIL ERROR] ...` ❌
   - `[EMAIL DISABLED] ...` (if EMAIL_ENABLED=false)

3. **If email fails**, the API response will include the verification URL for testing

## Gmail App Password Steps (Detailed)

1. **Enable 2-Step Verification:**
   - Go to: https://myaccount.google.com/security
   - Click "2-Step Verification"
   - Follow the setup process

2. **Create App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and your device
   - Click "Generate"
   - Copy the 16-character password (it looks like: `abcd efgh ijkl mnop`)

3. **Use in .env:**
   ```env
   SMTP_PASSWORD=abcdefghijklmnop
   ```
   (Remove spaces from the password)

## Alternative: Use Console Link (Development)

If you don't want to set up email right now:

1. Set `EMAIL_ENABLED=false` in `.env`
2. When you sign up, check the backend console/logs
3. The verification URL will be printed there
4. Copy and use that URL to verify your account

## Still Not Working?

1. Check backend logs for detailed error messages
2. Verify all environment variables are set correctly
3. Try a different email provider (Outlook, Yahoo, etc.)
4. Make sure backend server was restarted after changing `.env`

