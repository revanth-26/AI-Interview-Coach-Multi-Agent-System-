from datetime import datetime

def format_datetime(dt: datetime) -> str:
    """
    Standardizes datetime object representation formatting.
    """
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def sanitize_text(text: str) -> str:
    """
    Cleans raw resume text of special double spacing and leading/trailing blanks.
    """
    if not text:
        return ""
    return " ".join(text.split())
