import google.generativeai as genai
from transformers import PegasusTokenizer, PegasusForConditionalGeneration
from drafter.interfaces.ai_provider_interface import AIProviderInterface
from rapidfuzz import fuzz
import torch


class PegasusAIProvider(AIProviderInterface):
    """
    Step 1: Gemini extracts structured meaning without summarizing
    Step 2: Pegasus paraphrases into a human-friendly email
    """

    def __init__(self, api_key: str, model_name="models/gemini-1.5-flash"):
        # Configure Gemini
        genai.configure(api_key=api_key)
        self.gemini = genai.GenerativeModel(model_name)

        # Load Pegasus
        self.model_name = "tuner007/pegasus_paraphrase"
        self.tokenizer = PegasusTokenizer.from_pretrained(self.model_name)
        self.model = PegasusForConditionalGeneration.from_pretrained(self.model_name)

    def enhance_text(self, text: str) -> str:
        print("\n>>> USING PEGASUS PROVIDER <<<\n")

        meaning = self._extract_meaning(text)
        rewritten = self._pegasus_rewrite(meaning)

        if self._too_similar(text, rewritten):
            rewritten += "\n\nThank you for your cooperation and support."

        return rewritten

    def _extract_meaning(self, text: str) -> str:
        print("\n>>> GEMINI MEANING EXTRACTION <<<\n")

        prompt = f"""
Extract the FULL MEANING of this insurance email into 6–8 detailed bullet points.
Do NOT summarize or shorten.

Include:
- Customer name
- Claim ID
- List of missing documents
- Why the documents are needed
- Required customer action
- Expected tone (polite, supportive, professional)

Email:
{text}
"""

        try:
            resp = self.gemini.generate_content(prompt)
            return resp.text.strip()
        except:
            return text

    def _pegasus_rewrite(self, meaning: str) -> str:
        print("\n>>> PEGASUS REWRITE <<<\n")

        batch = self.tokenizer(
            meaning,
            truncation=True,
            padding="longest",
            max_length=256,
            return_tensors="pt",
        )

        translated = self.model.generate(
            **batch,
            max_length=256,
            num_beams=5
        )

        return self.tokenizer.decode(translated[0], skip_special_tokens=True)

    def _too_similar(self, original: str, rewritten: str) -> bool:
        return fuzz.ratio(original, rewritten) > 80
