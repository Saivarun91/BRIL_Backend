# Email Alert Setup Guide

This guide explains how to configure SMTP email alerts for the anomaly detection system.

## Quick Setup

1. **Copy the example environment file:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file with your email credentials:**
   ```
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-app-password
   SMTP_FROM_EMAIL=your-email@gmail.com
   DEFAULT_RECIPIENT_EMAILS=admin@example.com,caretaker@example.com
   ```

3. **Load environment variables before running:**
   - On Windows (PowerShell):
     ```powershell
     Get-Content .env | ForEach-Object { if ($_ -match '^([^=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process') } }
     ```
   - On Linux/Mac:
     ```bash
     export $(cat .env | xargs)
     ```

## Gmail Setup

If using Gmail, you need to:

1. **Enable 2-Factor Authentication** on your Google account
2. **Generate an App Password:**
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate a password for "Mail"
   - Use this password (not your regular Gmail password) in `SMTP_PASSWORD`

## Other Email Providers

### Outlook/Hotmail
```
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
```

### Yahoo
```
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587
```

### Custom SMTP
Use your email provider's SMTP settings.

## API Usage

### Check Manual with Email

Send a POST request to `/check_manual` with sensor values and email (email is **required**):

```json
{
  "xavg": 12.5,
  "yavg": 13.2,
  "zavg": 1.8,
  "resultant": 18.5,
  "email": "user@example.com",
  "message": "Optional custom message"
}
```

**Required fields:**
- `xavg`: X-axis average acceleration
- `yavg`: Y-axis average acceleration
- `zavg`: Z-axis average acceleration
- `email`: Email address to receive alerts

**Optional fields:**
- `resultant`: Resultant acceleration (auto-calculated if not provided)
- `message`: Custom message to include in alert email

If an alert is detected, the email will be sent **only** to the email provided in the request.

### Check Random

The `/check_random` endpoint accepts only an email address. The system generates random sensor values.

**GET Request:**
```
GET /check_random?email=user@example.com
```

**POST Request:**
```json
POST /check_random
{
  "email": "user@example.com"
}
```

The system will:
1. Generate random sensor values (xavg, yavg, zavg, resultant)
2. Check for anomalies
3. Send email alert **only** to the provided email if an alert is detected

## Email Content

The alert email includes:
- Timestamp
- Input type (manual/random)
- Severity score
- Sensor readings (xavg, yavg, zavg, resultant)
- Custom message (if provided)

## Troubleshooting

1. **Authentication Error:**
   - Verify your email and password are correct
   - For Gmail, use App Password, not regular password
   - Check if 2FA is enabled

2. **Connection Error:**
   - Verify SMTP_SERVER and SMTP_PORT are correct
   - Check firewall settings
   - Ensure your network allows SMTP connections

3. **No emails received:**
   - Check spam/junk folder
   - Verify recipient email addresses are correct
   - Check application logs for error messages

