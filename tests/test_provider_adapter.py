import os
import io
import urllib.error
import unittest
from unittest.mock import patch

from agents.providers.openai_compatible import (
    OpenAICompatibleProvider, ProviderConfig, ProviderNotConfigured,
    ProviderRequestError, provider_status,
)


class ProviderConfigTests(unittest.TestCase):
    def test_missing_environment_blocks_configuration(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ProviderNotConfigured):
                ProviderConfig.from_env()

    def test_local_provider_configuration(self):
        env = {
            "SYNA_LLM_BASE_URL": "http://127.0.0.1:11434/v1/",
            "SYNA_LLM_MODEL": "qwen2.5:3b",
        }
        with patch.dict(os.environ, env, clear=True):
            config = ProviderConfig.from_env()
        self.assertEqual(config.base_url, "http://127.0.0.1:11434/v1")
        self.assertEqual(config.model, "qwen2.5:3b")
        self.assertIsNone(config.api_key)

    def test_status_never_returns_api_key(self):
        env = {
            "SYNA_LLM_BASE_URL": "https://example.invalid/v1",
            "SYNA_LLM_MODEL": "model-x",
            "SYNA_LLM_API_KEY": "do-not-leak-this",
        }
        with patch.dict(os.environ, env, clear=True):
            status = provider_status()
        self.assertTrue(status["configured"])
        self.assertTrue(status["api_key_present"])
        self.assertNotIn("do-not-leak-this", str(status))

    def test_retries_transient_503_with_exponential_backoff_then_succeeds(self):
        config = ProviderConfig(
            base_url="https://generativelanguage.googleapis.com/v1beta/openai",
            model="gemini-helium",
            api_key="test-key",
            timeout_seconds=30,
        )

        class FakeResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return b'{"choices":[{"message":{"content":"ok"}}]}'

        errors = [
            urllib.error.HTTPError(
                "https://example.invalid", 503, "Unavailable", {}, io.BytesIO(b"")
            ),
            urllib.error.HTTPError(
                "https://example.invalid", 503, "Unavailable", {}, io.BytesIO(b"")
            ),
        ]
        with patch("urllib.request.urlopen", side_effect=[*errors, FakeResponse()]) as request, \
             patch("agents.providers.openai_compatible.time.sleep") as sleep:
            result = OpenAICompatibleProvider(config).chat(system="s", user="u")
        self.assertEqual(result, "ok")
        self.assertEqual(request.call_count, 3)
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [5, 10])

    def test_reports_final_attempt_count_after_persistent_503(self):
        config = ProviderConfig(
            base_url="https://generativelanguage.googleapis.com/v1beta/openai",
            model="gemini-helium",
            api_key="test-key",
            timeout_seconds=30,
        )
        error = urllib.error.HTTPError(
            "https://example.invalid", 503, "Unavailable", {}, io.BytesIO(b"")
        )
        with patch("urllib.request.urlopen", side_effect=error) as request, \
             patch("agents.providers.openai_compatible.time.sleep"):
            with self.assertRaisesRegex(ProviderRequestError, "after 4 attempt"):
                OpenAICompatibleProvider(config).chat(system="s", user="u")
        self.assertEqual(request.call_count, 4)

    def test_does_not_retry_non_transient_401(self):
        config = ProviderConfig(
            base_url="https://generativelanguage.googleapis.com/v1beta/openai",
            model="gemini-helium",
            api_key="test-key",
            timeout_seconds=30,
        )
        error = urllib.error.HTTPError(
            "https://example.invalid", 401, "Unauthorized", {}, io.BytesIO(b"")
        )
        with patch("urllib.request.urlopen", side_effect=error) as request, \
             patch("agents.providers.openai_compatible.time.sleep") as sleep:
            with self.assertRaises(ProviderRequestError):
                OpenAICompatibleProvider(config).chat(system="s", user="u")
        self.assertEqual(request.call_count, 1)
        sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
