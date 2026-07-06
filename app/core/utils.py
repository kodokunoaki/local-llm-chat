from html import escape


def safe_text(value: str) -> str:
    return escape(value.strip())


def model_label(model_name: str) -> str:
    clean_name = model_name.replace("_", " ").strip()
    return clean_name or "local model"


def compact_error(message: str) -> str:
    clean_message = " ".join(message.split())
    if len(clean_message) <= 140:
        return clean_message
    return f"{clean_message[:137]}..."
