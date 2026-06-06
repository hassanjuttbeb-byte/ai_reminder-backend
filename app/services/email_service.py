import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings

# Setup logger for the email service
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("email_service")


class EmailService:
    @staticmethod
    def send_email(subject: str, body_html: str, to_email: str) -> bool:
        """
        Sends an HTML email using SMTP configured in environment variables.
        Uses MIMEMultipart('alternative') with plain text + HTML parts so
        Gmail/Outlook correctly render the HTML version.
        If SMTP host/credentials are missing, falls back to logging the content.
        """
        from_email = settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME or "noreply@productivityagent.local"

        # Fallback logging if SMTP is not configured
        if not settings.SMTP_HOST or not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
            logger.info("--- MOCK EMAIL REMINDER SENT ---")
            logger.info(f"Recipient: {to_email}")
            logger.info(f"Sender:    {from_email}")
            logger.info(f"Subject:   {subject}")
            logger.info("Body (HTML formatted):")
            logger.info(body_html)
            logger.info("--------------------------------")
            return True

        try:
            # 'alternative' allows email clients to pick HTML over plain text
            msg = MIMEMultipart("alternative")
            msg["From"] = from_email
            msg["To"] = to_email
            msg["Subject"] = subject

            # Plain text fallback (shown if email client doesn't support HTML)
            plain_text = (
                f"Task Reminder\n\n"
                f"Subject: {subject}\n"
                f"Please view this email in an HTML-capable email client to see the full reminder."
            )

            # Attach plain text first, then HTML — clients prefer the last part
            msg.attach(MIMEText(plain_text, "plain", "utf-8"))
            msg.attach(MIMEText(body_html, "html", "utf-8"))

            # Establish secure SMTP connection
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.sendmail(from_email, to_email, msg.as_string())
            server.quit()
            logger.info(f"✅ Successfully sent HTML email to {to_email}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to send email to {to_email}: {str(e)}", exc_info=True)
            return False

    @classmethod
    def send_task_reminder(
        cls,
        to_email: str,
        task_title: str = "",
        task_description: str = "",
        agent_name: str | None = None,
    ) -> bool:
        """
        Sends a reminder email containing task details and the agent display name.
        """
        agent_display = agent_name or settings.AGENT_NAME
        subject = f"🔔 Reminder from {agent_display}"

        body_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Reminder</title>
</head>
<body style="margin:0; padding:0; background-color:#f4f6f9; font-family: 'Segoe UI', Arial, sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#f4f6f9; padding: 30px 0;">
    <tr>
      <td align="center">
        <table width="600" cellpadding="0" cellspacing="0"
               style="background-color:#ffffff; border-radius:12px;
                      box-shadow: 0 4px 20px rgba(0,0,0,0.08); overflow:hidden; max-width:600px;">

          <!-- Header -->
          <tr>
            <td style="background: linear-gradient(135deg, #1a73e8, #0d47a1);
                        padding: 30px 40px; text-align:center;">
              <h1 style="margin:0; color:#ffffff; font-size:24px; font-weight:700; letter-spacing:0.5px;">
                🔔 Reminder
              </h1>
            </td>
          </tr>

          <!-- Body -->
          <tr>
            <td style="padding: 36px 40px;">
              <div style="margin:0; color:#444; font-size:16px;">
                <p style="margin:0 0 8px 0; font-weight:600;">Task: {task_title or 'Untitled task'}</p>
                <p style="margin:0 0 12px 0;">{task_description or 'No description provided.'}</p>
                <p style="margin:0; color:#666; font-size:14px;">Sent by: {agent_display}</p>
              </div>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="background-color:#f8f9fa; padding: 20px 40px;
                        border-top: 1px solid #e8eaf0; text-align:center;">
              <p style="margin:0; font-size:12px; color:#9aa0ac;">
                This email was sent automatically by {agent_display}.
              </p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""

        return cls.send_email(subject, body_html, to_email)
