import logging
import time
from pathlib import Path
import sys

# --------------------------------------------------------------------
# FIX PYTHONPATH FOR IMPORTS
# --------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent   # project root: email_drafter/
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# --------------------------------------------------------------------
# IMPORTS
# --------------------------------------------------------------------
from services.approval_service import ApprovalService
from drafter.core.draft_service import DraftService

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class EmailToDraftService:
    """
    Convert Incoming Email → Draft
    --------------------------------
    Responsibilities:
      - Validate input email object
      - Skip low-priority emails
      - Ensure draft is not duplicated
      - Generate draft using template + AI
      - Save draft to approval queue
      - Auto-retry on AI failure
    """

    def __init__(
        self,
        draft_service: DraftService,
        approval_service: ApprovalService = None,
        max_retries: int = 2,
        backoff_seconds: float = 1.0
    ):
        self.draft_service = draft_service
        self.approval_service = approval_service or ApprovalService()
        self.max_retries = max_retries
        self.backoff_seconds = backoff_seconds

    # ----------------------------------------------------------------
    # INTERNAL: Retry mechanism for AI generation
    # ----------------------------------------------------------------
    def _generate_draft_with_retries(self, intent, sub_intent, customer_data):
        last_exc = None

        for attempt in range(1, self.max_retries + 2):
            try:
                draft = self.draft_service.generate_draft(intent, sub_intent, customer_data)
                return draft
            except Exception as e:
                last_exc = e
                logger.warning(
                    "Draft generation failed (%s/%s) for [%s / %s] — %s",
                    attempt, self.max_retries + 1, intent, sub_intent, e
                )
                time.sleep(self.backoff_seconds * attempt)

        # If all attempts fail → raise last exception
        logger.error(
            "Draft generation ultimately failed for [%s / %s] → %s",
            intent, sub_intent, last_exc
        )
        raise last_exc

    # ----------------------------------------------------------------
    # PUBLIC METHOD: Convert ONE email → ONE draft
    # ----------------------------------------------------------------
    def process_email(self, email_obj: dict):
        """
        email_obj required fields:
          - email_id
          - intent
          - sub_intent
          - customer_data  (dict)

        optional:
          - priority
          - customer_email
          - subject
          - draft_created
        """

        # 1️⃣ Validate email object
        required = ("email_id", "intent", "sub_intent", "customer_data")
        if not all(k in email_obj for k in required):
            raise ValueError(f"Missing required keys: {required}")

        # 2️⃣ Skip non-high priority emails
        if str(email_obj.get("priority", "high")).lower() != "high":
            logger.info("Skipping LOW-priority email: %s", email_obj["email_id"])
            return None

        # 3️⃣ Idempotency — avoid duplicate drafts
        if email_obj.get("draft_created"):
            logger.info("Draft already created for email %s — skipping", email_obj["email_id"])
            return None

        intent = email_obj["intent"]
        sub_intent = email_obj["sub_intent"]
        customer_data = email_obj["customer_data"]

        # 4️⃣ Generate draft (template fill + AI enhancement)
        draft = self._generate_draft_with_retries(intent, sub_intent, customer_data)

        # 5️⃣ Add email metadata to draft
        draft["email_id"] = email_obj["email_id"]
        draft["customer_email"] = email_obj.get("customer_email")
        draft["subject"] = email_obj.get("subject", f"{intent} - {sub_intent}")
        draft["source_priority"] = email_obj.get("priority", "high")

        # 6️⃣ Insert into approval queue
        queue = self.approval_service.load_queue()
        queue.append(draft)
        self.approval_service.save_queue(queue)

        logger.info("Draft %s added to approval queue from email %s",
                    draft["draft_id"], email_obj["email_id"])

        return draft
