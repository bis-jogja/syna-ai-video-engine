# SYNA Model Provider Bridge

The provider bridge supports OpenAI-compatible `/chat/completions` endpoints.
It can target a local Ollama server or a hosted compatible endpoint.

## Environment

Set these on the machine that runs the agent runtime, never in Git:
- `SYNA_LLM_BASE_URL`: base URL ending before `/chat/completions`
- `SYNA_LLM_MODEL`: exact model identifier
- `SYNA_LLM_API_KEY`: optional for local Ollama; provider-dependent otherwise

Example for a local Ollama service:
- Base URL: `http://127.0.0.1:11434/v1`
- Model: the exact model tag installed in Ollama

## Important

- This adapter does not install Ollama or download a model.
- It does not assume hosted inference is free.
- CI does not call a model and does not need credentials.
- The adapter must pass a live smoke test before agent activation.
- Do not expose the endpoint publicly without authentication and network controls.
- Agent tool permissions and task-level approvals remain separate requirements.
