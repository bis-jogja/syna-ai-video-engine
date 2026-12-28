"""Live, opt-in provider connectivity smoke test. Never prints credentials."""
from __future__ import annotations

from agents.providers.openai_compatible import (
    OpenAICompatibleProvider,
    ProviderConfig,
    ProviderNotConfigured,
    ProviderRequestError,
)


def main() -> int:
    try:
        config = ProviderConfig.from_env()
        provider = OpenAICompatibleProvider(config)
        reply = provider.chat(
            system="You are a concise SYNA agent connectivity tester.",
            user="Reply with exactly: SYNA_PROVIDER_OK",
            temperature=0,
        )
    except (ProviderNotConfigured, ProviderRequestError) as exc:
        print(f"PROVIDER_SMOKE_TEST_FAILED: {exc}")
        return 1

    if "SYNA_PROVIDER_OK" not in reply:
        print("PROVIDER_SMOKE_TEST_FAILED: model returned an unexpected response.")
        return 1

    print("PROVIDER_SMOKE_TEST_PASSED")
    print(f"Model: {config.model}")
    print("Credential: present but never displayed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
