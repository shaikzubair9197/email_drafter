import uuid

class IDGenerator:

    @staticmethod
    def generate():
        return f"DRF-{uuid.uuid4().hex[:8].upper()}"
