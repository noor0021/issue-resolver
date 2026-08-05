import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

PROVIDERS = {
    "gemini":     "https://generativelanguage.googleapis.com/v1beta/openai/",
    "groq":       "https://api.groq.com/openai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "cerebras":   "https://api.cerebras.ai/v1",
}


@dataclass(frozen=True)
class Config:
    provider: str
    base_url: str
    api_key: str
    model: str
    temperature: float
    request_timeout: int
    max_retries: int
    reasoning_effort: str | None


def load_config() -> Config:
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    if provider not in PROVIDERS:
        raise ValueError(
            f"Unknown provider {provider!r}. Pick one of: {', '.join(PROVIDERS)}"
        )

    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise ValueError("LLM_API_KEY not set. Copy .env.example to .env and fill it in.")

    model = os.getenv("LLM_MODEL")
    if not model:
        raise ValueError("LLM_MODEL not set.")

    return Config(
        provider=provider,
        base_url=PROVIDERS[provider],
        api_key=api_key.strip(),
        model=model.strip(),
        temperature=float(os.getenv("LLM_TEMPERATURE", "0")),
        request_timeout=int(os.getenv("LLM_TIMEOUT", "60")),
        max_retries=int(os.getenv("LLM_MAX_RETRIES", "5")),
        reasoning_effort=os.getenv("LLM_REASONING_EFFORT") or None,
    )
