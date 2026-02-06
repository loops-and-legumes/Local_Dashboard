import requests
from bs4 import BeautifulSoup
import re
import config


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}


def fetch_local_events():
    """
    Scrape the top 5 upcoming events from the Visit Lewes 'What's On' page.
    Events are in div.Highlight elements containing:
      - div.Name > a  (title + link)
      - p.Desc        (description)
      - div.Dates      (date range)
    """
    try:
        resp = requests.get(config.EVENTS_URL, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        highlights = soup.select("div.Highlight")
        events = []

        for item in highlights:
            # Title and link from div.Name > a
            name_div = item.select_one("div.Name")
            if not name_div:
                continue
            link_tag = name_div.select_one("a")
            if not link_tag:
                continue

            title = link_tag.get_text(strip=True)
            href = link_tag.get("href", "")
            if href and not href.startswith("http"):
                href = f"https://www.visitlewes.co.uk{href}"

            if not title:
                continue

            # Date from div.Dates
            date_text = ""
            dates_div = item.select_one("div.Dates")
            if dates_div:
                raw = dates_div.get_text(separator=" ", strip=True)
                # Clean up "OpeningsSeason15th October 2025-12th April 2026"
                raw = raw.replace("Openings", "").replace("Season", "").strip()
                # Remove extra whitespace
                date_text = re.sub(r"\s+", " ", raw).strip()

            # Description from p.Desc
            desc_text = ""
            desc_el = item.select_one("p.Desc")
            if desc_el:
                desc_text = desc_el.get_text(strip=True)[:120]

            events.append({
                "name": title,
                "date": date_text,
                "description": desc_text,
                "link": href,
            })

        if events:
            return events[:5]

        return _fallback_events()

    except Exception:
        return _fallback_events()


def _fallback_events():
    """Fallback when scraping fails — provide a direct link."""
    return [
        {
            "name": "Visit Lewes — What's On",
            "date": "Browse all upcoming events",
            "description": "",
            "link": config.EVENTS_URL,
        },
    ]
