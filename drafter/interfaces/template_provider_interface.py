from abc import ABC, abstractmethod

class TemplateProviderInterface(ABC):

    @abstractmethod
    def get_template(self, intent: str, sub_intent: str):
        """Return template and placeholders."""
        pass
