# modules/email_manager.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import settings
import re

def parse_nl_email(text: str):
    """
    Very naive NL parser to extract to/subject/body with keywords.
    Expected pattern examples:
      "send email to alice@example.com subject hello body how are you"
    """
    text = text.replace("\n", " ")
    to_match = re.search(r"to ([\w\.\-+]+@[\w\.\-]+\.\w+)", text, re.I)
    subject_match = re.search(r"subject (.+?) (body |$)", text, re.I)
    body_match = re.search(r"body (.+)$", text, re.I)
    if not to_match:
        return None
    to = to_match.group(1)
    subject = subject_match.group(1).strip() if subject_match else "No Subject"
    body = body_match.group(1).strip() if body_match else ""
    return {"to": to, "subject": subject, "body": body}

def preview_email(parsed: dict):
    return f"To: {parsed['to']}\nSubject: {parsed['subject']}\nBody: {parsed['body'][:300]}"

def send_email(to: str, subject: str, body: str):
    host = settings.SMTP_HOST
    port = settings.SMTP_PORT
    user = settings.EMAIL_ADDRESS
    password = settings.EMAIL_PASSWORD
    if not user or not password or user.startswith("your_"):
        return "SMTP credentials not configured in config/settings.py or environment variables."
    try:
        msg = MIMEMultipart()
        msg["From"] = user
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        server = smtplib.SMTP(host, port)
        server.starttls()
        server.login(user, password)
        server.sendmail(user, to, msg.as_string())
        server.quit()
        return f"Email sent to {to}"
    except Exception as e:
        return f"Failed to send email: {e}"
