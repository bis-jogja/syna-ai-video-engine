# n8n for SYNA AI Studio

n8n is the workflow-orchestration service for scheduled jobs, webhooks, approvals, and integrations. It runs as a separate Docker service; it is not installed into the Node.js video-engine container.

## Local self-host setup

Requirements: Docker Engine and the Docker Compose plugin.

1. Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

2. Generate a private encryption key:

   ```bash
   openssl rand -hex 32
   ```

   Put the generated value in `.env` as `N8N_ENCRYPTION_KEY`. Keep it secret and back it up securely. Losing it can make stored credentials unusable.

3. Start n8n:

   ```bash
   docker compose up -d n8n
   ```

4. Open `http://localhost:5678` on the Docker host and create the owner account.

5. Check logs and stop the service:

   ```bash
   docker compose logs -f n8n
   docker compose down
   ```

The named Docker volume `n8n_data` persists workflows, settings, and credentials across container restarts. Do not run `docker compose down -v` unless you intend to delete that data.

## Remote/cloud deployment

The compose file binds port 5678 to 127.0.0.1, so it is not directly exposed to the public internet. For remote access, place an HTTPS reverse proxy on the same host and set `N8N_HOST`, `N8N_PROTOCOL=https`, and `WEBHOOK_URL=https://your-domain/` in the private `.env` file. Configure the proxy's forwarded headers and websocket support according to n8n's deployment documentation. Do not expose the editor over plain public HTTP.

This repository does not provision a VPS, domain, TLS certificate, or always-on server. Those may cost money. A Docker Compose file alone does not create a cloud runtime.

## SYNA integration boundary

n8n can orchestrate future engine jobs using HTTP Request and Webhook nodes. The current video engine does not yet expose a production render API, so no end-to-end render workflow is connected here. The intended flow is:

```text
Schedule / Webhook
      |
      v
n8n validation and job orchestration
      |
      v
SYNA render API (to be implemented)
      |
      v
MP4 output + review/approval
      |
      v
Manual publishing approval
```

Keep the final human review gate. No social upload should happen automatically.

## License and cost

The self-hosted Community Edition is available without a subscription for qualifying internal use under n8n's Sustainable Use License. It is not OSI open source. Hosting it still requires a machine that stays online; VPS, storage, bandwidth, and domain costs are separate. Do not offer customers direct access to build or edit workflows on your hosted n8n instance without checking the applicable commercial license.

Official references:
- https://docs.n8n.io/hosting/installation/docker/
- https://support.n8n.io/article/can-i-use-your-license-for-my-use-case

## Current status

- Docker Compose deployment definition: committed.
- Example environment template: committed.
- Container pulled/started: not yet tested.
- n8n owner account: not created.
- SYNA render workflow/API: not yet connected.
