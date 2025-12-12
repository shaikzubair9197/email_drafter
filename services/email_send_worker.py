# --- FIX PYTHONPATH ---
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
# -----------------------

import logging
from datetime import datetime

from services.approval_service import ApprovalService
from services.send_service import SendService

logger = logging.getLogger(__name__)


def send_all_approved():
    approval = ApprovalService()
    sender = SendService()

    queue = approval.load_queue()
    approved = approval.get_approved_drafts(queue)

    if not approved:
        logger.info("No approved drafts to send.")
        return

    for draft in approved:
        to_email = draft.get("customer_email")
        subject = draft.get("subject")
        body = draft.get("final_draft")

        result = sender.send(to_email, subject, body)

        if result.get("success"):
            draft["sent_at"] = datetime.now().isoformat()
            draft["sent_status"] = "sent"

            approval.move_to_sent(draft)
            queue = approval.remove_from_queue(queue, draft["draft_id"])
            logger.info("Sent & archived %s", draft["draft_id"])

        else:
            draft["sent_status"] = "failed"
            draft["sent_error"] = result["error"]
            approval.save_queue(queue)
            logger.warning("Send failed %s", draft["draft_id"])
