# main.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file (GEMINI_API_KEY, etc.)
load_dotenv()

# --------------------
# Provider / Core Imports
# --------------------
from drafter.providers.json_template_provider import JSONTemplateProvider
from drafter.providers.gemini_ai_provider import GeminiAIProvider
from drafter.core.draft_service import DraftService


def build_drafter():
    """
    Build the drafter system with full dependency injection.
    This is the SINGLE source of truth for:

      - EmailToDraftService
      - process_incoming_emails.py
      - Background workers
      - Streamlit UI (if needed)

    Ensures ALL components use the same:
      - Template provider
      - Gemini AI rewrite engine
      - Draft generation logic
    """

    # ----------------------------
    # 1) Load templates.json
    # ----------------------------
    template_path = Path("drafter/templates.json")
    if not template_path.exists():
        raise FileNotFoundError(
            f"Templates file not found at: {template_path}\n"
            "Make sure drafter/templates.json exists."
        )

    template_provider = JSONTemplateProvider(str(template_path))

    # ----------------------------
    # 2) Load Gemini API key
    # ----------------------------
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "\n❌ Missing GEMINI_API_KEY environment variable.\n"
            "Add this to your .env file:\n\n"
            "   GEMINI_API_KEY=your-api-key-here\n"
        )

    # ----------------------------
    # 3) Create AI Provider (Gemini)
    # ----------------------------
    ai_provider = GeminiAIProvider(api_key)

    # ----------------------------
    # 4) Create & return DraftService
    # ----------------------------
    return DraftService(template_provider, ai_provider)


# ------------------------------------------------------
# Optional manual smoke test when running:
#     python main.py
# ------------------------------------------------------
if __name__ == "__main__":
    drafter = build_drafter()
    print("\n✅ Drafter system successfully initialized.\n")
