# 📧 Email Setup Guide

## Do You Need Google Keys?

**Short Answer:** No, you don't need Google OAuth keys! You can use Gmail with an **App Password** (simpler) or other email services.

## Email Options

### Option 1: Gmail with App Password (Recommended - No OAuth Keys Needed)

**Steps:**
1. Go to your Google Account: https://myaccount.google.com/
2. Enable 2-Step Verification (required for App Passwords)
3. Go to: https://myaccount.google.com/apppasswords
4. Create a new App Password for "Mail"
5. Copy the 16-character password (no spaces)

**Add to your `.env` file:**
```env
EMAIL_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
FROM_EMAIL=your-email@gmail.com
```

### Option 2: Other Email Providers

#### Outlook/Hotmail
```env
EMAIL_ENABLED=true
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USERNAME=your-email@outlook.com
SMTP_PASSWORD=your-password
FROM_EMAIL=your-email@outlook.com
```

#### Yahoo Mail
```env
EMAIL_ENABLED=true
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587
SMTP_USERNAME=your-email@yahoo.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your-email@yahoo.com
```

#### SendGrid (Professional Service)
```env
EMAIL_ENABLED=true
SMTP_SERVER=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USERNAME=apikey
SMTP_PASSWORD=your-sendgrid-api-key
FROM_EMAIL=your-verified-email@domain.com
```

#### AWS SES
```env
EMAIL_ENABLED=true
SMTP_SERVER=email-smtp.us-east-1.amazonaws.com
SMTP_PORT=587
SMTP_USERNAME=your-aws-smtp-username
SMTP_PASSWORD=your-aws-smtp-password
FROM_EMAIL=your-verified-email@domain.com
```

## Development Mode (No Email Setup)

If you don't want to set up email right now, the system will work without it:

```env
EMAIL_ENABLED=false
```

When `EMAIL_ENABLED=false`, the verification link will be printed in the console/logs and returned in the API response for testing.

## Testing Email

1. Set up your email credentials in `.env`
2. Set `EMAIL_ENABLED=true`
3. Try signing up with an email
4. Check your inbox (and spam folder)

## Troubleshooting

### Gmail "Less secure app access" error
- Use App Password instead of regular password
- Enable 2-Step Verification first

### Connection timeout
- Check firewall settings
- Verify SMTP server and port
- Try port 465 with SSL instead of 587 with TLS

### Authentication failed
- Double-check username and password
- For Gmail, make sure you're using App Password, not regular password
- Ensure 2-Step Verification is enabled

## Security Notes

- **Never commit `.env` file to git**
- App Passwords are safer than regular passwords
- For production, consider using professional email services (SendGrid, AWS SES, etc.)

