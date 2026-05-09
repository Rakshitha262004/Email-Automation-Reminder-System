# email_sender.py - Core email sending logic using smtplib

import smtplib
import logging
from email.message import EmailMessage
from datetime import datetime
from src.utils import get_env_variable, is_dry_run, get_current_timestamp

logger = logging.getLogger(__name__)


def load_template(template_path: str) -> str:
    """
    Loads email template from a .txt file.
    
    Args:
        template_path: Path to the template file
    Returns:
        Template string content
    """
    try:
        with open(template_path, "r") as file:
            template = file.read()
        logger.info(f"Template loaded: {template_path}")
        return template
    except FileNotFoundError:
        logger.error(f"Template file not found: {template_path}")
        raise


def personalize_email(template: str, contact: dict, reminder: dict) -> tuple:
    """
    Replaces placeholders in template with actual contact/reminder data.
    
    Args:
        template: Email template with {placeholder} fields
        contact:  Dictionary with contact details
        reminder: Dictionary with reminder details
    Returns:
        Tuple of (subject, body)
    """
    # Merge contact and reminder data for template filling
    data = {**contact, **reminder}
    
    # Fill the template with actual values
    filled = template.format(**data)
    
    # Split subject from body (first line is subject)
    lines = filled.strip().split("\n")
    subject_line = lines[0].replace("Subject:", "").strip()
    body = "\n".join(lines[2:]).strip()  # Skip blank line after subject
    
    return subject_line, body


def send_email(to_email: str, subject: str, body: str) -> dict:
    """
    Sends a single email via Gmail SMTP.
    
    In DRY RUN mode: Simulates sending without actual email.
    In LIVE mode:    Connects to Gmail SMTP and sends real email.
    
    Args:
        to_email: Recipient email address
        subject:  Email subject
        body:     Email body content
    Returns:
        Dictionary with status, timestamp, and details
    """
    timestamp = get_current_timestamp()
    
    # ─── DRY RUN MODE ────────────────────────────────────────────────
    if is_dry_run():
        logger.info(f"[DRY RUN] Simulated email to: {to_email} | Subject: {subject}")
        print(f"\n{'='*60}")
        print(f"  📧 DRY RUN EMAIL SIMULATION")
        print(f"{'='*60}")
        print(f"  TO      : {to_email}")
        print(f"  SUBJECT : {subject}")
        print(f"  TIME    : {timestamp}")
        print(f"{'='*60}")
        print(f"  BODY PREVIEW:")
        print(f"  {body[:150]}...")
        print(f"{'='*60}\n")
        
        return {
            "status": "simulated",
            "email": to_email,
            "subject": subject,
            "timestamp": timestamp,
            "error": None
        }
    
    # ─── LIVE MODE ───────────────────────────────────────────────────
    try:
        sender_email = get_env_variable("EMAIL_ADDRESS")
        sender_password = get_env_variable("EMAIL_PASSWORD")
        smtp_server = get_env_variable("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(get_env_variable("SMTP_PORT", "587"))
        
        # Create email message object
        msg = EmailMessage()
        msg["From"] = sender_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.set_content(body)
        
        # Connect to Gmail SMTP server with TLS encryption
        with smtplib.SMTP(smtp_server, smtp_port) as smtp:
            smtp.ehlo()
            smtp.starttls()                             # Encrypt connection
            smtp.login(sender_email, sender_password)  # Login with app password
            smtp.send_message(msg)                     # Send the email
        
        logger.info(f"✅ Email sent to: {to_email} | Subject: {subject}")
        return {
            "status": "sent",
            "email": to_email,
            "subject": subject,
            "timestamp": timestamp,
            "error": None
        }
    
    except smtplib.SMTPAuthenticationError:
        error_msg = "Authentication failed. Check your Gmail App Password."
        logger.error(f"❌ {error_msg} | To: {to_email}")
        return {
            "status": "failed",
            "email": to_email,
            "subject": subject,
            "timestamp": timestamp,
            "error": error_msg
        }
    
    except smtplib.SMTPException as e:
        error_msg = str(e)
        logger.error(f"❌ SMTP Error sending to {to_email}: {error_msg}")
        return {
            "status": "failed",
            "email": to_email,
            "subject": subject,
            "timestamp": timestamp,
            "error": error_msg
        }
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"❌ Unexpected error sending to {to_email}: {error_msg}")
        return {
            "status": "failed",
            "email": to_email,
            "subject": subject,
            "timestamp": timestamp,
            "error": error_msg
        }