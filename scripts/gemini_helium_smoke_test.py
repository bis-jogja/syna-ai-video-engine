"""One-request manual smoke test for Gemini Helium.

The API key is read from the environment and is never printed.
"""
from __future__ import annotations

import sys
from pathlib import Path

# Make the repository root importable when this file is run directly by Actions.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agents.providers.openai_compatible import (  # noqa: E402
    OpenAICompatibleProvider,
    ProviderConfig,
    ProviderNotConfigured,
    ProviderRequestError,
)


def main() -> int:
    try:
        config = ProviderConfig.from_env()
        if not config.api_key:
            raise ProviderNotConfigured(
                "Set the GEMINI_API_KEY repository secret for this workflow."
            )
        reply = OpenAICompatibleProvider(config).chat(
            system=(
                "You are performing a connectivity check. "
                "Reply with exactly SYNA_HELIUM_OK and no other text."
            ),
            user="Confirm the connection with the required marker.",
            temperature=0.0,
        )
    except (ProviderNotConfigured, ProviderRequestError) as exc:
        print(f"SMOKE_TEST_FAILED: {exc}", file=sys.stderr)
        return 1

    if "SYNA_HELIUM_OK" not in reply:
        print(
            "SMOKE_TEST_FAILED: Provider responded, but the expected marker "
            "was not present. The response itself is suppressed.",
            file=sys.stderr,
        )
        return 1

    print("SMOKE_TEST_OK: Gemini Helium answered one test request.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
