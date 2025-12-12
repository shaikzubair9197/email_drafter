# --- FIX PYTHONPATH ---
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
# -----------------------

import os
import smtplib
from email.message import EmailMessage
import logging

logger = logging.getLogger(__name__)


class SendService:

    def __init__(self):
        self.host = os.environ.get("SMTP_HOST")
        self.port = int(os.environ.get("SMTP_PORT", "587"))
        self.user = os.environ.get("SMTP_USER")
        self.password = os.environ.get("SMTP_PASSWORD")
        self.from_email = os.environ.get("FROM_EMAIL", self.user)

    def send(self, to, subject, body):
        if not (self.host and self.user and self.password):
            raise RuntimeError("SMTP not configured")

        msg = EmailMessage()
        msg["From"] = self.from_email
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)

        try:
            with smtplib.SMTP(self.host, self.port) as s:
                s.starttls()
                s.login(self.user, self.password)
                s.send_message(msg)

            return {"success": True}

        except Exception as e:
            logger.exception("SMTP Error: %s", e)
            return {"success": False, "error": str(e)}
