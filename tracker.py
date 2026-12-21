import json
import os
import re
import sys
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = BASE_DIR / "products.json"
STATE_FILE = BASE_DIR / "state.json"
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "").strip()
USER_AGENT = "HMT-Kohinoor-Stock-Tracker/1.0 (personal availability checker)"
TIMEOUT = 25


class CheckError(Exception):
    pass


def load_products():
    with PRODUCTS_FILE.open(encoding="utf-8") as handle:
        products = json.load(handle)
    if not isinstance(products, list) or not products:
        raise CheckError("products.json must contain a non-empty list")
    for item in products:
        if not item.get("name") or not item.get("url", "").startswith("https://www.hmtwatches.in/"):
            raise CheckError(f"Invalid product entry: {item!r}")
    return products


def load_state():
    if not STATE_FILE.exists():
        return {}
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError) as exc:
        raise CheckError(f"Cannot read state file safely: {exc}") from exc


def check_product(session, product):
    response = session.get(product["url"], timeout=TIMEOUT)
    if response.status_code in (403, 429):
        raise CheckError(f"HMT returned HTTP {response.status_code}; stopping to avoid stressing or bypassing the store.")
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    page_text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True))
    title = product["name"]
    position = page_text.lower().find(title.lower())
    if position < 0:
        raise CheckError(f"Product title not found on page: {title}")

    # The product's own purchase controls are near its title and price.
    # Ignore generic quick-view/cart controls later in the page.
    section = page_text[position:position + 900].lower()

    if "out of stock" in section or "notify me" in section:
        return "out"
    if "add to cart" in section and "out of stock" not in section:
        return "in"

    raise CheckError(f"Could not confidently determine stock status for: {title}")


def send_notification(session, product):
    if not NTFY_TOPIC:
        raise CheckError("Missing NTFY_TOPIC environment variable / GitHub Actions secret.")

    # Topic is deliberately supplied as a secret and never written to logs.
    url = "https://ntfy.sh/" + NTFY_TOPIC
    message = (
        f"{product['name']} is showing as IN STOCK on the official HMT store.\n"
        f"Price and availability may change; verify and order directly from HMT.\n"
        f"{product['url']}"
    )
    response = session.post(
        url,
        data=message.encode("utf-8"),
        headers={
            "Title": "HMT Kohinoor Quartz is back in stock",
            "Priority": "high",
            "Tags": "watch,white_check_mark",
            "Click": product["url"],
        },
        timeout=TIMEOUT,
    )
    response.raise_for_status()


def main():
    products = load_products()
    old_state = load_state()
    new_state = {}
    alerts = []
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"})

    for index, product in enumerate(products):
        status = check_product(session, product)
        previous = old_state.get(product["url"])
        new_state[product["url"]] = status
        print(f"{product['name']}: {status} (previous: {previous or 'baseline'})")

        # First run is a quiet baseline. Notify only on a confirmed restock.
        if previous == "out" and status == "in":
            alerts.append(product)

        # Be polite to the store; five-minute workflow interval is not a reason
        # to hammer ten product pages simultaneously.
        if index < len(products) - 1:
            time.sleep(2)

    # Send all alerts before saving state. If ntfy fails, this run fails and
    # the previous state remains, allowing the notification to be retried.
    for product in alerts:
        send_notification(session, product)
        print(f"Restock notification sent: {product['name']}")

    STATE_FILE.write_text(
        json.dumps(new_state, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Completed {len(products)} product checks; {len(alerts)} restock alert(s).")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
