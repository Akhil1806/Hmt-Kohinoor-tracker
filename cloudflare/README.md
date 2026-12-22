# Cloudflare scheduler setup

This Worker is the external free scheduler for the HMT Kohinoor tracker. It triggers the existing GitHub Actions workflow every 30 minutes; the Python stock checker and ntfy delivery remain unchanged.

## 1. Create a narrowly scoped GitHub token

1. Open GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens.
2. Generate a token with a short expiry (for example, 90 days).
3. Resource owner: `Akhil1806`.
4. Repository access: **Only select repositories** → `Hmt-Kohinoor-tracker`.
5. Repository permissions: **Actions: Read and write**. No other repository permissions are needed.
6. Generate the token. Do not paste it into chat or commit it to this repository.

## 2. Deploy the Worker in Cloudflare

1. Create/sign in to a Cloudflare account at https://dash.cloudflare.com/ (Workers Free is sufficient).
2. Go to **Workers & Pages** → **Create** → **Create Worker**.
3. Name it `hmt-kohinoor-dispatcher` and deploy the starter Worker once.
4. Open the Worker → **Edit code**. Replace the editor contents with the complete contents of [src/index.js](src/index.js), then deploy.
5. Open **Settings** → **Variables and Secrets**. Add a secret:
   - Name: `GITHUB_TOKEN`
   - Value: the fine-grained GitHub token created in step 1.
6. Open **Settings** → **Triggers** → **Cron Triggers** and add:
   - `7,37 * * * *`
   - Time zone is UTC. This runs at :07 and :37 every hour (also :07 and :37 India time).

The repository also contains `wrangler.toml` with the same trigger for CLI deployments. If you use the dashboard, configure the Cron Trigger in the dashboard as above.

## 3. Verify

- In Cloudflare, open the Worker → **Logs** and check for a successful dispatch after the next :07 or :37 UTC slot.
- In GitHub, open **Actions** → **HMT Kohinoor Stock Monitor**. New runs should show event **workflow_dispatch**.
- The first run after deployment may take until the next scheduled slot (up to 30 minutes).
- Keep the GitHub token private. If it expires, scheduled dispatches will fail until the Worker secret is updated.

## Cost and limitations

Cloudflare Workers Free includes scheduled triggers and is sufficient for 48 dispatches per day. GitHub Actions still runs the Python job, so this removes dependence on GitHub's cron scheduler, not on GitHub Actions availability. Cloudflare and GitHub may have service interruptions.
