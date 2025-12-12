from abc import ABC, abstractmethod

class AIProviderInterface(ABC):

    @abstractmethod
    def enhance_text(self, text: str) -> str:
        """Enhance text using AI provider."""
        pass
