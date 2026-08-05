import random
import time
from dataclasses import dataclass

from openai import OpenAI, APIStatusError, APITimeoutError, APIConnectionError

from agent.config import Config, load_config

RETRYABLE_STATUS = {408, 409, 429, 500, 502, 503, 504}


@dataclass
class LLMResponse:
    text: str
    prompt_tokens: int
    completion_tokens: int
    attempts: int
    latency_s: float

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


def _retry_after(error) -> float | None:
    """Groq returns a retry-after header on 429. Trust it over our own guess."""
    response = getattr(error, "response", None)
    if response is None:
        return None
    raw = response.headers.get("retry-after")
    try:
        return float(raw) if raw else None
    except (TypeError, ValueError):
        return None


class LLMClient:
    def __init__(self, config: Config | None = None):
        self.config = config or load_config()
        self._client = OpenAI(
            api_key=self.config.api_key,
            base_url=self.config.base_url,
            timeout=self.config.request_timeout,
            max_retries=0,
        )
        self.calls = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.rate_limit_hits = 0
        self.last_rate_limit_headers: dict[str, str] = {}

    def complete(self, prompt: str, system: str | None = None) -> LLMResponse:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        kwargs = {}
        if self.config.reasoning_effort:
            kwargs["extra_body"] = {"reasoning_effort": self.config.reasoning_effort}

        started = time.monotonic()
        last_error = None

        for attempt in range(1, self.config.max_retries + 1):
            server_delay = None

            try:
                raw = self._client.chat.completions.with_raw_response.create(
                    model=self.config.model,
                    messages=messages,
                    temperature=self.config.temperature,
                    **kwargs,
                )
            except (APITimeoutError, APIConnectionError) as e:
                last_error = e
            except APIStatusError as e:
                if e.status_code not in RETRYABLE_STATUS:
                    raise
                if e.status_code == 429:
                    self.rate_limit_hits += 1
                last_error = e
                server_delay = _retry_after(e)
            else:
                self.last_rate_limit_headers = {
                    k: v for k, v in raw.headers.items()
                    if k.lower().startswith("x-ratelimit")
                }
                resp = raw.parse()

                usage = resp.usage
                pt = getattr(usage, "prompt_tokens", 0) or 0
                ct = getattr(usage, "completion_tokens", 0) or 0

                self.calls += 1
                self.prompt_tokens += pt
                self.completion_tokens += ct

                return LLMResponse(
                    text=resp.choices[0].message.content or "",
                    prompt_tokens=pt,
                    completion_tokens=ct,
                    attempts=attempt,
                    latency_s=time.monotonic() - started,
                )

            if attempt < self.config.max_retries:
                if server_delay is not None:
                    delay = server_delay + random.uniform(0, 0.5)
                else:
                    delay = min(2 ** (attempt - 1), 30) + random.uniform(0, 1)
                print(f"  [llm] attempt {attempt} failed "
                      f"({type(last_error).__name__}), retrying in {delay:.1f}s")
                time.sleep(delay)

        raise RuntimeError(
            f"LLM call failed after {self.config.max_retries} attempts"
        ) from last_error

    def usage_summary(self) -> str:
        total = self.prompt_tokens + self.completion_tokens
        left = self.last_rate_limit_headers.get("x-ratelimit-remaining-tokens", "?")
        return (f"{self.calls} calls | {self.prompt_tokens} in | "
                f"{self.completion_tokens} out | {total} total | "
                f"{self.rate_limit_hits} rate limits | {left} tokens left this minute")
