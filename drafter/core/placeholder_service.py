class PlaceholderService:

    @staticmethod
    def fill(template: str, placeholders: list, customer_data: dict):
        text = template
        for key in placeholders:
            value = customer_data.get(key, "___")
            text = text.replace("{" + key + "}", str(value))
        return text
