# HMT Kohinoor Quartz Stock Alerts

A personal GitHub Actions monitor for Kohinoor Quartz watches on the official HMT Watches store. It checks the ten listed variants every 30 minutes and sends an ntfy push notification when a product changes from out of stock to in stock.

## Setup

1. Install the ntfy Android app: https://play.google.com/store/apps/details?id=io.heckel.ntfy
2. Choose a long, random, hard-to-guess topic name (for example, generate one with a password manager). Subscribe to that topic in the ntfy app. Keep the topic private; anyone who knows it may be able to publish messages to it.
3. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Create a secret named `NTFY_TOPIC` and paste the exact same topic name as its value.
5. Open **Actions**, enable workflows if GitHub prompts, select **HMT Kohinoor Stock Monitor**, and click **Run workflow**. Tick **Send a test push notification** to verify ntfy first; leave it unticked for a normal stock check.

**Initial scan is deliberately silent:** it records the current known status of each product without sending alerts. Later notifications are sent only for a confirmed out-of-stock → in-stock transition.

## Monitored watches

Ten Kohinoor Quartz B1 variants are listed in [products.json](products.json). Automatic Kohinoor models are excluded. Product names and pages were checked against HMT's official store, but HMT can change or remove listings.

## Schedule

A Cloudflare Worker triggers the GitHub Actions workflow at minute 7 and 37 of every hour (UTC), which is every 30 minutes. GitHub's own cron schedule is disabled to avoid duplicate runs. See [cloudflare/README.md](cloudflare/README.md) for deployment instructions.

## Safety and behaviour

- Reads product pages on the official HMT store only.
- Does not sign in, add items to cart, or place orders.
- Does not bypass CAPTCHA, access controls, or rate limits.
- HTTP errors, blocked pages, and unrecognised stock text are treated as unknown, never as in stock or out of stock.
- HTTP 403 or 429 stops the run without changing saved stock state.
- The ntfy topic is stored as a GitHub Actions secret and is not included in this public repository.
- The state file is committed only after a successful complete scan.

## Manual run

Use **Actions → HMT Kohinoor Stock Monitor → Run workflow**.

## Disclaimer

Unofficial personal availability monitor. Not affiliated with HMT Limited. Availability can change between checks, and a notification does not reserve stock.
