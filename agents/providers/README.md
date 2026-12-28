# SYNA Model Provider Bridge

SYNA uses the Gemini API through Google AI Studio's OpenAI-compatible endpoint.

## Rp0 provider profile

- Base URL: `https://generativelanguage.googleapis.com/v1beta/openai`
- Model candidate: `gemini-3.8-flash`
- API key: create a key in Google AI Studio and store it only as a secret.

Google lists Gemini 3.8 Flash as available on the Free Tier for standard text input/output. Free-tier rate limits are account/project-specific and shown in AI Studio. Do not enable billing or select paid-only models/features. Google Search grounding is not available on the Free Tier for this model family.

Official references:
- Pricing: https://ai.google.dev/gemini-api/docs/pricing
- OpenAI compatibility: https://ai.google.dev/gemini-api/docs/openai
- Rate limits: https://ai.google.dev/gemini-api/docs/rate-limits
- API keys: https://aistudio.google.com/apikey

## Environment

Set these on the machine that runs the agent runtime, never in Git:
- `SYNA_LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai`
- `SYNA_LLM_MODEL=gemini-3.8-flash`
- `SYNA_LLM_API_KEY`: Google AI Studio API key stored as a secret/environment variable.

## Safety rules

- Keep the Google project on Free Tier. Do not link Cloud Billing or add prepaid credits.
- Use only model IDs explicitly marked Free Tier in the pricing table and visible in the user's AI Studio project.
- Do not enable paid-only grounding, image generation, or other metered tools.
- No fallback to another model/provider is configured.
- CI does not call a model except when the manual provider smoke-test workflow is deliberately dispatched.
- The adapter must pass a live smoke test before agent activation.
- Never commit API keys, print them in logs, or paste them into chat.
- Free-tier prompts/responses may be used by Google to improve products; do not send confidential or sensitive material.
