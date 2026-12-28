import os
import unittest
from unittest.mock import patch

from agents.providers.openai_compatible import (
    ProviderConfig, ProviderNotConfigured, provider_status,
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


if __name__ == "__main__":
    unittest.main()
