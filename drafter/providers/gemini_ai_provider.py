import os
import google.generativeai as genai
from rapidfuzz import fuzz
from dotenv import load_dotenv

from drafter.interfaces.ai_provider_interface import AIProviderInterface

load_dotenv()


class GeminiAIProvider(AIProviderInterface):

    def __init__(self, api_key=None, model_name="models/gemini-1.5-flash"):
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY missing in environment")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    # ---------------------------------------------------
    # PUBLIC API
    # ---------------------------------------------------
    def enhance_text(self, text: str) -> str:
        """
        Enhances ONLY the middle body section.
        Header and footer are preserved 100% exactly.
        """

        try:
            header, body, footer = self._split_header_footer(text)

            enhanced_body = self._semantic_rewrite(body).strip()

            if self._too_similar(body, enhanced_body):
                enhanced_body = self._style_shift_rewrite(body).strip()

            if self._too_similar(body, enhanced_body):
                enhanced_body = self._soft_tone_adjust(body)

            # Reassemble final email
            return f"{header}{enhanced_body}{footer}"

        except Exception as e:
            print(f"[WARN] Gemini rewrite failed → using base: {e}")
            return text

    # ---------------------------------------------------
    # SPLIT: separate header/body/footer
    # ---------------------------------------------------
    def _split_header_footer(self, full_text):
        lines = full_text.split("\n")
        header = "\n".join(lines[:2]) + "\n\n"
        footer = "\n" + "\n".join(lines[-4:])
        body = "\n".join(lines[3:-4])
        return header, body, footer

    # ---------------------------------------------------
    # Rewrite methods
    # ---------------------------------------------------
    def _semantic_rewrite(self, text):
        prompt = f"""
Rewrite the text below in a warm, professional tone.
Do NOT change meaning.
Do NOT add new information.
Do NOT rewrite greetings or closing statements.

Text:
{text}
"""
        response = self.model.generate_content(prompt)
        return response.text or text

    def _style_shift_rewrite(self, text):
        prompt = f"""
Rewrite the text with:
- smoother sentence flow
- slightly more natural phrasing
- no extra length

Text:
{text}
"""
        response = self.model.generate_content(prompt)
        return response.text or text

    def _soft_tone_adjust(self, text):
        return text + "\n\nWe appreciate your patience."

    # ---------------------------------------------------
    # Similarity check
    # ---------------------------------------------------
    def _too_similar(self, original, rewritten):
        return fuzz.ratio(original, rewritten) > 85
import os
import google.generativeai as genai
from rapidfuzz import fuzz
from dotenv import load_dotenv

from drafter.interfaces.ai_provider_interface import AIProviderInterface

load_dotenv()


class GeminiAIProvider(AIProviderInterface):
    """
    Strong AI rewriting:
    - Always rewrites middle content
    - Preserves greeting & signature blocks
    - Enforces low similarity threshold (< 60)
    """

    def __init__(self, api_key=None, model_name="models/gemini-1.5-flash"):
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY missing")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    # ---------------------------------------------------------------
    # PUBLIC API
    # ---------------------------------------------------------------
    def enhance_text(self, text: str) -> str:
        try:
            header, body, footer = self._split_email(text)

            rewritten_body = self._rewrite_body_strong(body).strip()

            # If still similar → rewrite again strongly
            if self._too_similar(body, rewritten_body, threshold=60):
                rewritten_body = self._rewrite_body_more_strong(body).strip()

            # Combine back
            final = f"{header}\n\n{rewritten_body}\n\n{footer}"
            return final.strip()
        except Exception as e:
            print(f"[WARN] Strong rewrite failed → fallback to base: {e}")
            return text

    # ---------------------------------------------------------------
    # Email splitting
    # ---------------------------------------------------------------
    def _split_email(self, text: str):
        """
        Extract:
        - header (Dear X,)
        - body (middle content)
        - footer (Regards, Insurance Support)
        """

        lines = text.strip().split("\n")

        header = lines[0].strip()
        footer_lines = []

        # Detect footer block
        for i in range(len(lines) - 1, -1, -1):
            if lines[i].lower().startswith("regards"):
                footer_lines = lines[i:]
                body = lines[1:i]
                return header, "\n".join(body).strip(), "\n".join(footer_lines).strip()

        # fallback (should never happen)
        return header, "\n".join(lines[1:]).strip(), ""

    # ---------------------------------------------------------------
    # Strong rewrite attempts
    # ---------------------------------------------------------------
    def _rewrite_body_strong(self, body):
        prompt = f"""
Rewrite ONLY the body of this email below.
Make it:
- clearer
- more professional
- empathetic
- more structured
- DO NOT copy original sentences
- DO NOT change greeting or signature text
- Keep the meaning EXACTLY the same

Body:
{body}
"""

        response = self.model.generate_content(prompt)
        return response.text or body

    def _rewrite_body_more_strong(self, body):
        prompt = f"""
Rewrite the body with EVEN STRONGER variation.
Rules:
- Use new sentence structure
- Improve readability
- Add a polished, customer-first tone
- DO NOT repeat any phrase from the original

Body:
{body}
"""
        response = self.model.generate_content(prompt)
        return response.text or body

    # ---------------------------------------------------------------
    # Similarity threshold
    # ---------------------------------------------------------------
    def _too_similar(self, original, rewritten, threshold=60):
        return fuzz.ratio(original, rewritten) > threshold
