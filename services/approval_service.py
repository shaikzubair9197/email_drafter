# services/approval_service.py
import json
from pathlib import Path
from datetime import datetime

APPROVAL_FILE = Path("data/approval_queue.json")
SENT_FILE = Path("data/sent_emails.json")


class ApprovalService:
    """
    Handles ONLY approval queue operations.
    """

    def load_queue(self):
        if not APPROVAL_FILE.exists():
            return []
        with open(APPROVAL_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_queue(self, queue):
        with open(APPROVAL_FILE, "w", encoding="utf-8") as f:
            json.dump(queue, f, indent=2, ensure_ascii=False)

    def save_edited_message(self, queue, draft_id, edited_text):
        for item in queue:
            if item.get("draft_id") == draft_id:
                item["final_draft"] = edited_text
        self.save_queue(queue)

    def update_status(self, queue, draft_id, status, reviewer, note):
        for item in queue:
            if item.get("draft_id") == draft_id:
                item["status"] = status
                item["reviewer"] = reviewer
                item["review_note"] = note
                item["reviewed_at"] = datetime.now().isoformat()
        self.save_queue(queue)

    # Helpers for send flow:
    def get_approved_drafts(self, queue):
        """Return list of drafts with status == 'approved' and not yet sent"""
        return [d for d in queue if d.get("status") == "approved" and not d.get("sent_at")]

    def move_to_sent(self, draft):
        """Append draft to sent_emails.json (archive)"""
        sent = []
        if SENT_FILE.exists():
            with open(SENT_FILE, "r", encoding="utf-8") as f:
                sent = json.load(f)
        sent.append(draft)
        with open(SENT_FILE, "w", encoding="utf-8") as f:
            json.dump(sent, f, indent=2, ensure_ascii=False)

    def remove_from_queue(self, queue, draft_id):
        """Remove a draft by id from queue and persist"""
        new_queue = [d for d in queue if d.get("draft_id") != draft_id]
        self.save_queue(new_queue)
        return new_queue
