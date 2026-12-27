# Termux local n8n trial (Android)

This is a **one-production trial setup**, not a 24/7 production server. It runs n8n locally on the Android phone. Keep Termux open while testing.

## Important compatibility note

The official n8n npm distribution is the 2.x line. n8n 3.x is no longer published to npm and requires a Docker-based installation. Termux on Android is not an officially supported n8n production platform. This procedure is an experimental local test only; it may fail if an upstream native dependency does not support Android/ARM64.

## Install on the phone

1. Install Termux from its official F-Droid or GitHub release source. Avoid the outdated Play Store build.
2. Open Termux and run:

   ```bash
   pkg update -y && pkg upgrade -y
   pkg install -y nodejs-lts python make clang git
   node -v
   npm -v
   ```

3. Check that Node.js is in the supported range 20.19 through 24.x. If it is outside that range, stop rather than forcing the install.
4. Install the last npm-supported major line:

   ```bash
   npm install -g n8n@2
   ```

5. Start n8n locally:

   ```bash
   termux-wake-lock
   mkdir -p "$HOME/.n8n"
   n8n start
   ```

6. On the same phone, open this address in the browser:

   ```text
   http://127.0.0.1:5678
   ```

7. Create the local owner account. Keep the phone unlocked or allow Termux to run unrestricted in Android battery settings during the trial. Do not expose port 5678 to the public internet.

## Stop and restart

- Stop n8n with Ctrl+C in Termux.
- Restart with `n8n start`.
- The `~/.n8n` folder stores local settings and credentials. Do not delete it if you want to keep the trial setup.
- Release the wake lock after the test with `termux-wake-unlock`.

## SYNA trial boundary

For the first test, n8n is only the local workflow console/orchestrator. The actual heavy video render remains on GitHub Actions' temporary runner, not on the phone. A GitHub workflow must be triggered through a secured GitHub token before this can become an integrated pipeline. Never paste a personal access token into chat, a public repository, or a workflow JSON export.

This local n8n instance is not reachable by GitHub Actions over the public internet. It can still be used manually on the phone for local workflow testing. A remote webhook would require a secure tunnel or public host, which is deliberately excluded from this Rp0 first trial.

## Current status checklist

- Termux installed by user: pending
- Node.js version checked: pending
- n8n npm 2.x installed: pending
- Local UI opens at 127.0.0.1:5678: pending
- GitHub Actions trigger connected: pending
- End-to-end SYNA render: pending

## Official references

- n8n npm installation: https://docs.n8n.io/deploy/host-n8n/install-options/install-with-npm/
- n8n install requirements: https://docs.n8n.io/deploy/host-n8n/install-options/production-requirements/
- Termux: https://termux.dev/
