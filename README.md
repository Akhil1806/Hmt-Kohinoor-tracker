# HMT Kohinoor Quartz Stock Alerts

A small GitHub Actions monitor for the official HMT Watches store. It checks the listed **Kohinoor Quartz** variants every five minutes and sends an ntfy push notification when a product changes from out of stock to in stock.

## What it monitors

Only the ten Kohinoor Quartz variants listed in `products.json`. Automatic/ mechanical Kohinoor models are excluded.

## Setup

1. Install the ntfy Android app: https://play.google.com/store/apps/details?id=io.heckel.ntfy
2. In the app, subscribe to a long, hard-to-guess topic name of your choice. Treat the topic name like a password; do not publish it.
3. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Add a secret named `NTFY_TOPIC` with exactly the same topic name.
5. Open **Actions**, enable workflows if GitHub prompts, select **HMT Kohinoor Stock Monitor**, and run it once manually.

The first scan establishes a baseline. If a watched model is already in stock during that first scan, it will send an alert. Later alerts are sent only for confirmed out-of-stock → in-stock transitions.

## Schedule

The workflow is scheduled with `*/5 * * * *` (every five minutes, UTC). GitHub scheduled runs are best-effort and may be delayed; they are not guaranteed to start at the exact minute.

## Safety and behaviour

- Reads product pages on the official HMT store only.
- Does not sign in, add items to cart, or place orders.
- Does not bypass CAPTCHA, access controls, or rate limits.
- HTTP errors, blocked pages, and unrecognised stock text are treated as **unknown**, never as out of stock or in stock.
- If HMT returns HTTP 403 or 429, the run stops without changing saved stock state.
- The notification topic is stored as a GitHub Actions secret and is not included in this public repository.
- The state file is committed only when a product's known stock status changes.

## Monitored products

See [products.json](products.json). Prices and availability can change at any time; always verify on HMT's official product page before ordering.

## Manual run

Use **Actions → HMT Kohinoor Stock Monitor → Run workflow**.

## Disclaimer

Unofficial personal availability monitor. Not affiliated with HMT Limited. Availability can change between checks, and a notification does not reserve stock.
