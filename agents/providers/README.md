# SYNA Model Provider Bridge

SYNA uses the Gemini API through Google's OpenAI-compatible Chat Completions endpoint.

## Rp0 provider profile: Gemini Helium

- Base URL: `https://generativelanguage.googleapis.com/v1beta/openai`
- Model: `gemini-helium`
- Google AI Studio plan: keep the project on **Free tier**.
- GitHub repository secret: `GEMINI_API_KEY`

Google's current Gemini API documentation lists Gemini Helium Standard input and output as free of charge on the Free Tier. Rate limits still apply and are project/model-specific. Check the project's active limits in AI Studio before increasing agent concurrency.

Official references:
- OpenAI compatibility: https://ai.google.dev/gemini-api/docs/openai
- Models: https://ai.google.dev/gemini-api/docs/models
- Pricing: https://ai.google.dev/gemini-api/docs/pricing
- Rate limits: https://ai.google.dev/gemini-api/docs/rate-limits
- API keys: https://aistudio.google.com/apikey

## GitHub Actions setup

Add one repository secret:

- Name: `GEMINI_API_KEY`
- Value: the API key copied from Google AI Studio

Do not put the key in source files, workflow YAML, issue comments, logs, or chat.

After the secret is saved, open **Actions → SYNA Gemini Helium Smoke Test → Run workflow**. This manually runs one small text request and reports success/failure without displaying the key.

## Runtime environment

The GitHub Actions workflow maps the repository secret to the provider adapter's environment:

- `SYNA_LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai`
- `SYNA_LLM_MODEL=gemini-helium`
- `SYNA_LLM_API_KEY` is populated from `secrets.GEMINI_API_KEY`

## Free-tier safety rules

- Keep the Google AI Studio project on Free Tier. Do not link Cloud Billing or add prepaid credits.
- Use the Standard Gemini Helium endpoint only. Do not select Priority, Batch, paid-only models, Google Search grounding, or Google Maps grounding.
- Do not add an automatic paid fallback.
- Start with a single smoke-test request. Do not dispatch all 35 agents concurrently.
- Free-tier rate limits are enforced per project and can be exceeded even when the API key itself is valid.
- Google states that Free Tier prompts and responses may be used to improve its products. Do not send confidential or sensitive information through this profile.
- Never commit, print, or paste API keys into chat.
