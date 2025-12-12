import json
from drafter.interfaces.template_provider_interface import TemplateProviderInterface


class JSONTemplateProvider(TemplateProviderInterface):
    """
    Loads templates.json and returns:
      { template: "...", placeholders: [...] }
    """

    def __init__(self, file_path: str):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                self.templates = json.load(f)
        except FileNotFoundError:
            raise RuntimeError(f"Template file not found: {file_path}")
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Invalid JSON in template file: {e}")

    def get_template(self, intent: str, sub_intent: str):
        return self.templates.get(intent, {}).get(sub_intent)
