import os
import datetime
from dotenv import load_dotenv

from drafter.core.placeholder_service import PlaceholderService
from drafter.utils.id_generator import IDGenerator

load_dotenv()


class DraftService:

    # -------------------------------------------------------------------
    # GLOBAL CONSISTENT HEADER + FOOTER (for all emails)
    # -------------------------------------------------------------------
    HEADER = "Dear {name},\n\n"

    FOOTER = (
        "\n\nIf you need any further clarification, please feel free to reply to this email.\n"
        "Our team is here to assist you.\n\n"
        "Regards,\n"
        "Insurance Support Team"
    )

    # -------------------------------------------------------------------

    def __init__(self, template_provider, ai_provider):
        self.template_provider = template_provider
        self.ai_provider = ai_provider

        # AI enhancement weight (0.0 → base only, 1.0 → AI only)
        try:
            self.ai_weight = float(os.getenv("AI_ENHANCEMENT_WEIGHT", "0.70"))
        except:
            self.ai_weight = 0.70

        self.ai_weight = max(0.0, min(1.0, self.ai_weight))  # clamp 0–1

    # -------------------------------------------------------------------

    def generate_draft(self, intent: str, sub_intent: str, customer_data: dict):

        # 1️⃣ Fetch the template (BODY ONLY)
        template_entry = self.template_provider.get_template(intent, sub_intent)
        if not template_entry:
            return {"error": "Template not found"}

        template_body = template_entry["template"]  # only the middle body
        placeholders = template_entry["placeholders"]

        # 2️⃣ Fill the body placeholders
        filled_body = PlaceholderService.fill(template_body, placeholders, customer_data)

        # 3️⃣ Construct the FULL TEMPLATE (header + body + footer)
        base_full_email = (
            self.HEADER.format(**customer_data)
            + filled_body.strip()
            + self.FOOTER
        )

        # 4️⃣ AI Enhancement (on the full email)
        ai_version = self.ai_provider.enhance_text(base_full_email)

        # 5️⃣ Blend template + AI according to weight
        final_email = self._blend_texts(base_full_email, ai_version, self.ai_weight)

        # 6️⃣ Return structured draft object
        return {
            "draft_id": IDGenerator.generate(),
            "intent": intent,
            "sub_intent": sub_intent,
            "customer_data": customer_data,
            "base_draft": base_full_email,
            "final_draft": final_email,
            "status": "pending",
            "attachments": [],
            "timestamp": datetime.datetime.now().isoformat()
        }

    # -------------------------------------------------------------------
    # Blending between Base Template Email vs AI-enhanced Email
    # -------------------------------------------------------------------
    def _blend_texts(self, base, ai, w):
        """
        w = AI contribution (0 = base only, 1 = AI only)
        """

        if w <= 0:
            return base
        if w >= 1:
            return ai

        # Soft merge by line
        base_lines = base.split("\n")
        ai_lines = ai.split("\n")

        max_len = max(len(base_lines), len(ai_lines))
        base_lines += [""] * (max_len - len(base_lines))
        ai_lines += [""] * (max_len - len(ai_lines))

        merged = []
        for b, a in zip(base_lines, ai_lines):
            if a.strip() == "":
                merged.append(b)
            else:
                # Blend structure → base + AI rewrite influence
                merged.append(f"{b}\n{a}")

        return "\n".join(merged)
