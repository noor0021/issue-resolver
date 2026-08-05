import sys

from openai import APIError

from agent.llm import LLMClient


def main() -> int:
    prompt = " ".join(sys.argv[1:]) or "Reply with exactly: pong"

    try:
        client = LLMClient()
    except ValueError as e:
        print(f"config error: {e}", file=sys.stderr)
        return 2

    print(f"provider={client.config.provider}  model={client.config.model}")
    print(f"reasoning_effort={client.config.reasoning_effort}\n")

    try:
        resp = client.complete(prompt)
    except APIError as e:
        print(f"api error: {e}", file=sys.stderr)
        return 1

    print(resp.text)
    print(f"\n--- {resp.latency_s:.2f}s")
    print(client.usage_summary())
    return 0


if __name__ == "__main__":
    sys.exit(main())
