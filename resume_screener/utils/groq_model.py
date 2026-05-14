import os

def get_groq_model() -> str:
    """Model id for Groq API; override with GROQ_MODEL in .env."""
    m = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    return m.strip() or "llama-3.3-70b-versatile"
