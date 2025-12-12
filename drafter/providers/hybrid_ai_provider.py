import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from drafter.interfaces.ai_provider_interface import AIProviderInterface
from rapidfuzz import fuzz


class HybridAIProvider(AIProviderInterface):
    """
    Hybrid rewrite engine:
    Step 1: Gemini extracts meaning.
    Step 2: Local T5 paraphraser rewrites the text.
    """

    def __init__(self, api_key: str, model_name="models/gemini-1.5-flash"):
        # Configure Gemini
        genai.configure(api_key=api_key)
        self.gemini = genai.GenerativeModel(model_name)

        # Load local free T5 paraphraser
        self.tokenizer = AutoTokenizer.from_pretrained("ramsrigouthamg/t5_paraphraser")
        self.model = AutoModelForSeq2SeqLM.from_pretrained("ramsrigouthamg/t5_paraphraser")

    def enhance_text(self, text: str) -> str:
        meaning = self._extract_meaning(text)
        rewritten = self._paraphrase_locally(meaning)

        # Enforce variation
        if self._too_similar(text, rewritten):
            rewritten = rewritten + "\n\nThank you for your cooperation."

        return rewritten

    # ---------- INTERNAL METHODS ----------

    def _extract_meaning(self, text: str) -> str:
        """
        Force pure semantic abstraction, NOT bullet points matching the email.
        """

        prompt = f"""
Summarize the meaning of the email below into 4–6 short facts, WITHOUT copying any words or phrases.

Rules:
- Do NOT copy any bullet points or sentences.
- Only extract the intent and meaning.
- Use completely different wording.
- No formatting from the original.

Email:
{text}
"""

        try:
            response = self.gemini.generate_content(prompt)
            return response.text.strip()
        except:
            return text

    def _paraphrase_locally(self, meaning: str) -> str:
        """
        Paraphrase meaning into a warm email.
        """

        input_text = (
            "paraphrase this into a polite and empathetic insurance email: "
            + meaning
            + " </s>"
        )

        encoding = self.tokenizer.encode_plus(
            input_text, return_tensors="pt", max_length=512, truncation=True
        )

        output = self.model.generate(
            input_ids=encoding["input_ids"],
            attention_mask=encoding["attention_mask"],
            max_length=256,
            num_beams=5,
            temperature=1.1
        )

        return self.tokenizer.decode(output[0], skip_special_tokens=True)


    def _too_similar(self, original: str, rewritten: str) -> bool:
        similarity = fuzz.ratio(original, rewritten)
        return similarity > 80
