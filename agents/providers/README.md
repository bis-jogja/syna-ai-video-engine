# SYNA Model Provider Bridge

The provider bridge supports OpenAI-compatible `/chat/completions` endpoints.
It can target a local Ollama server or a hosted compatible endpoint.

## Recommended Rp0 hosted smoke-test profile

OpenRouter currently lists the following free model variant:
- Base URL: `https://openrouter.ai/api/v1`
- Model: `nvidia/nemotron-3-ultra-550b-a55b:free`
- API key: create one at https://openrouter.ai/settings/keys

OpenRouter documents free-variant limits of 20 requests/minute and 50 requests/day for accounts that have not purchased credits. Free endpoints can be capacity-limited or change availability. Do not purchase credits to raise the limit; SYNA's default budget remains Rp0.
Sources: https://openrouter.ai/nvidia/nemotron-3-ultra-550b-a55b%3Afree
https://openrouter.ai/docs/api_reference/limits

## Environment

Set these on the machine that runs the agent runtime, never in Git:
- `SYNA_LLM_BASE_URL`: base URL ending before `/chat/completions`
- `SYNA_LLM_MODEL`: exact model identifier
- `SYNA_LLM_API_KEY`: API key stored as a secret/environment variable

Example for OpenRouter:
- `SYNA_LLM_BASE_URL=https://openrouter.ai/api/v1`
- `SYNA_LLM_MODEL=nvidia/nemotron-3-ultra-550b-a55b:free`

Example for a local Ollama service:
- Base URL: `http://127.0.0.1:11434/v1`
- Model: the exact model tag installed in Ollama

## Important

- This adapter does not install Ollama or download a model.
- A `:free` model is free only when the request is routed to its free endpoint; never configure a paid fallback.
- CI does not call a model and does not need credentials.
- The adapter must pass a live smoke test before agent activation.
- Do not expose the endpoint publicly without authentication and network controls.
- Agent tool permissions and task-level approvals remain separate requirements.
- Never commit API keys, print them in logs, or paste them into chat.
