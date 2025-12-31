"""
Email service for sending verification emails.
Supports Gmail SMTP and other email providers.
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails via SMTP."""
    
    def __init__(self):
        # Email configuration from environment variables
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")  # Gmail App Password
        self.from_email = os.getenv("FROM_EMAIL", self.smtp_username)
        self.enabled = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
        
        logger.info(f"Email Service initialized - Enabled: {self.enabled}")
        if self.enabled:
            logger.info(f"SMTP Server: {self.smtp_server}:{self.smtp_port}")
            logger.info(f"From Email: {self.from_email}")
            if not self.smtp_username or not self.smtp_password:
                logger.warning("SMTP credentials not configured!")
    
    def send_verification_email(self, to_email: str, verification_url: str) -> bool:
        """
        Send verification email to user.
        Returns True if successful, False otherwise.
        """
        if not self.enabled:
            logger.info(f"[EMAIL DISABLED] Verification link for {to_email}: {verification_url}")
            return False
        
        if not self.smtp_username or not self.smtp_password:
            logger.error(f"[EMAIL NOT CONFIGURED] SMTP credentials missing. Verification link for {to_email}: {verification_url}")
            return False
        
        try:
            logger.info(f"Attempting to send verification email to {to_email}")
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = "Verify Your Memory Assistant Account"
            
            # Plain text version
            text = f"""
Welcome to Memory Assistant!

Thank you for signing up. Please verify your email address by clicking the link below:

{verification_url}

This link will expire in 24 hours. If you didn't create an account, please ignore this email.

Best regards,
Memory Assistant Team
            """
            
            # HTML version
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
            </head>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; background: #f9f9f9;">
                    <div style="background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                        <h2 style="color: #667eea; margin-top: 0;">Welcome to Memory Assistant!</h2>
                        <p>Thank you for signing up. Please verify your email address by clicking the button below:</p>
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="{verification_url}" 
                               style="background-color: #667eea; color: white; padding: 12px 30px; 
                                      text-decoration: none; border-radius: 8px; display: inline-block; font-weight: bold;">
                                Verify Email Address
                            </a>
                        </div>
                        <p style="color: #666; font-size: 0.9em;">Or copy and paste this link into your browser:</p>
                        <p style="word-break: break-all; color: #667eea; font-size: 0.85em; background: #f0f0f0; padding: 10px; border-radius: 4px;">{verification_url}</p>
                        <p style="color: #999; font-size: 0.85em; margin-top: 30px; border-top: 1px solid #eee; padding-top: 20px;">
                            This link will expire in 24 hours. If you didn't create an account, please ignore this email.
                        </p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Attach both plain text and HTML
            part1 = MIMEText(text, 'plain')
            part2 = MIMEText(html, 'html')
            msg.attach(part1)
            msg.attach(part2)
            
            # Send email
            logger.info(f"Connecting to SMTP server {self.smtp_server}:{self.smtp_port}")
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=10) as server:
                logger.info("Starting TLS...")
                server.starttls()
                logger.info(f"Logging in as {self.smtp_username}")
                server.login(self.smtp_username, self.smtp_password)
                logger.info("Sending email...")
                server.send_message(msg)
            
            logger.info(f"[SUCCESS] Verification email sent to {to_email}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"[EMAIL ERROR] Authentication failed: {str(e)}")
            logger.error("Please check your SMTP username and password (use Gmail App Password if using Gmail)")
            return False
        except smtplib.SMTPException as e:
            logger.error(f"[EMAIL ERROR] SMTP error: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"[EMAIL ERROR] Failed to send email to {to_email}: {str(e)}")
            logger.exception("Full error details:")
            return False


# Singleton instance
email_service = EmailService()
