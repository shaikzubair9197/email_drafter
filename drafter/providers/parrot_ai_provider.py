import google.generativeai as genai
from drafter.interfaces.ai_provider_interface import AIProviderInterface
from parrot import Parrot
from rapidfuzz import fuzz
import torch


class ParrotAIProvider(AIProviderInterface):
    """
    Hybrid paraphraser:
    Step 1: Gemini extracts meaning (safe).
    Step 2: Parrot paraphraser rewrites into an empathetic email.
    """

    def __init__(self, api_key: str, model_name="models/gemini-1.5-flash"):
        # Configure Gemini
        genai.configure(api_key=api_key)
        self.gemini = genai.GenerativeModel(model_name)

        # Load Parrot paraphraser (best free paraphraser)
        self.parrot = Parrot(model_tag="prithivida/parrot_paraphraser_on_T5")

    def enhance_text(self, text: str) -> str:
        meaning = self._extract_meaning(text)
        rewritten = self._parrot_rewrite(meaning)

        # Ensure variation
        if self._too_similar(text, rewritten):
            rewritten += "\n\nWe appreciate your cooperation and are here to help at every step."

        return rewritten

    # ---------------- INTERNAL METHODS ---------------- #

    def _extract_meaning(self, text: str) -> str:
        prompt = f"""
Extract ONLY the essential meaning of this insurance email in 3–6 short points.
Do NOT copy any sentences or bullet formatting from the original.
Use completely different wording.

Email:
{text}
"""
        try:
            response = self.gemini.generate_content(prompt)
            return response.text.strip()
        except:
            return text

    def _parrot_rewrite(self, meaning: str) -> str:
        """
        Parrot paraphrases meaning into an empathetic professional email.
        """

        try:
            paraphrases = self.parrot.augment(
                input_phrase=meaning,
                use_gpu=torch.cuda.is_available(),
                diversity_ranker="levenshtein",
                max_return_phrases=1,
                max_length=256
            )

            for para in paraphrases:
                return para[0]

            return meaning

        except Exception:
            return meaning

    def _too_similar(self, original: str, rewritten: str) -> bool:
        similarity = fuzz.ratio(original, rewritten)
        return similarity > 80
