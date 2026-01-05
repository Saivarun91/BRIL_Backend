import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List, Optional

# Try to load .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, use environment variables directly

# -------------------------------------------------
# SMTP CONFIGURATION
# -------------------------------------------------
# These can be set via environment variables for security
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL", SMTP_USERNAME)

# Default recipient emails (can be overridden)
DEFAULT_RECIPIENT_EMAILS = os.getenv("DEFAULT_RECIPIENT_EMAILS", "").split(",")
DEFAULT_RECIPIENT_EMAILS = [email.strip() for email in DEFAULT_RECIPIENT_EMAILS if email.strip()]


def send_alert_email(
    recipient_emails: List[str],
    features: dict,
    severity: float,
    input_type: str = "manual",
    custom_message: Optional[str] = None
) -> dict:
    """
    Send an alert email when anomaly is detected.
    
    Args:
        recipient_emails: List of email addresses to send alert to
        features: Dictionary containing sensor features (xavg, yavg, zavg, resultant)
        severity: Anomaly severity/distance score
        input_type: Type of input ("manual" or "random")
        custom_message: Optional custom message to include
    
    Returns:
        Dictionary with success status and message
    """
    if not recipient_emails:
        return {
            "success": False,
            "message": "No recipient emails provided"
        }
    
    if not SMTP_USERNAME or not SMTP_PASSWORD:
        return {
            "success": False,
            "message": "SMTP credentials not configured. Please set SMTP_USERNAME and SMTP_PASSWORD environment variables."
        }
    
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SMTP_FROM_EMAIL
        msg['To'] = ", ".join(recipient_emails)
        msg['Subject'] = "🚨 ANOMALY ALERT - Unusual Activity Detected"
        
        # Create email body
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        body = f"""
ANOMALY DETECTION ALERT

An unusual activity pattern has been detected by the Quantum Anomaly Detection System.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

DETECTION DETAILS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Timestamp: {timestamp}
Input Type: {input_type.upper()}
Severity Score: {severity:.4f}
Status: ALERT ⚠️

SENSOR READINGS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

X-Axis Average: {features.get('xavg', 'N/A'):.4f}
Y-Axis Average: {features.get('yavg', 'N/A'):.4f}
Z-Axis Average: {features.get('zavg', 'N/A'):.4f}
Resultant Acceleration: {features.get('resultant', 'N/A'):.4f}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ ACTION REQUIRED: Please check on the individual immediately.

This is an automated alert from the Quantum Anomaly Detection System.
If this is a false alarm, please verify the sensor readings.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        if custom_message:
            body += f"\nAdditional Information: {custom_message}\n"
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.send_message(msg)
        
        return {
            "success": True,
            "message": f"Alert email sent successfully to {len(recipient_emails)} recipient(s)",
            "recipients": recipient_emails
        }
    
    except smtplib.SMTPAuthenticationError:
        return {
            "success": False,
            "message": "SMTP authentication failed. Please check your email credentials."
        }
    except smtplib.SMTPException as e:
        return {
            "success": False,
            "message": f"SMTP error occurred: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to send email: {str(e)}"
        }


def get_recipient_emails(user_email: Optional[str] = None) -> List[str]:
    """
    Get list of recipient emails.
    If user_email is provided, it's added to the default list.
    
    Args:
        user_email: Optional email provided by user
    
    Returns:
        List of email addresses
    """
    emails = list(DEFAULT_RECIPIENT_EMAILS)
    
    if user_email and user_email.strip():
        email_clean = user_email.strip()
        if email_clean not in emails:
            emails.append(email_clean)
    
    return emails

