import json
import logging
from pathlib import Path
import sys

# -------------------------------------------------------------
# FIX import paths (project root)
# -------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from main import build_drafter
from services.email_to_draft_service import EmailToDraftService
from services.approval_service import ApprovalService


logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# -------------------------------------------------------------
# FILE PATHS
# -------------------------------------------------------------
INCOMING = ROOT / "data" / "incoming_emails.json"
PROCESSED = ROOT / "data" / "processed_emails.json"


def load_json(path):
    if not path.exists():
        return []
    with open(path, "r") as f:
        return json.load(f)


def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


# -------------------------------------------------------------
# MAIN PROCESSOR
# -------------------------------------------------------------
def process_incoming_emails():
    logger.info("🔍 Loading incoming emails...")

    incoming = load_json(INCOMING)
    processed = load_json(PROCESSED)

    if not incoming:
        logger.info("No new incoming emails found.")
        return

    # Build engine (templates + AI)
    drafter = build_drafter()

    email_service = EmailToDraftService(
        draft_service=drafter,
        approval_service=ApprovalService()
    )

    logger.info("📨 Processing %d emails...", len(incoming))

    updated_incoming = []

    for email in incoming:
        email_id = email.get("email_id")
        logger.info("➡️  Processing email %s", email_id)

        try:
            draft = email_service.process_email(email)

            if draft:
                logger.info("✔ Draft created: %s", draft["draft_id"])
                email["draft_created"] = True
            else:
                logger.info("⚠ Email %s skipped (low priority or already processed)", email_id)

        except Exception as e:
            logger.error("❌ Failed to process email %s — %s", email_id, e)
            email["draft_created"] = False

        updated_incoming.append(email)
        processed.append(email)

    # Save updates
    save_json(PROCESSED, processed)

    # Clear incoming file (optional) OR keep updated state  
    # Here: we clear (standard ETL pattern)
    save_json(INCOMING, [])

    logger.info("🎉 Completed processing incoming emails.")
    logger.info("Processed count: %d", len(updated_incoming))


# -------------------------------------------------------------
# Script entry point
# -------------------------------------------------------------
if __name__ == "__main__":
    process_incoming_emails()
