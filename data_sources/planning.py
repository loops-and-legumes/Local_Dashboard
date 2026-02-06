import requests
from bs4 import BeautifulSoup
import pandas as pd
import config


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.5",
}


def fetch_planning_applications():
    """
    Fetch the 5 most recent planning applications for Laughton from the
    Wealden District Council planning portal.
    Returns a DataFrame with Reference, Location, Description, Date Validated, and Status.
    """
    session = requests.Session()
    session.headers.update(HEADERS)

    try:
        # Step 1: Accept the disclaimer to get a valid session
        session.post(config.PLANNING_DISCLAIMER_URL, timeout=15)

        # Step 2: Load the search page to get the verification token
        r2 = session.get(config.PLANNING_BASE_URL, timeout=15)
        r2.raise_for_status()
        soup = BeautifulSoup(r2.text, "html.parser")

        # Find the advanced search form (the one with an Address field)
        token = ""
        for form in soup.find_all("form", action="/Search/Results"):
            tok_input = form.find("input", {"name": "__RequestVerificationToken"})
            addr_input = form.find("input", {"name": "Address"})
            if tok_input and addr_input:
                token = tok_input.get("value", "")
                break

        # Step 3: Submit search for Laughton
        form_data = {
            "__RequestVerificationToken": token,
            "SearchPlanning": "true",
            "SearchBuildingControl": "false",
            "SearchEnforcement": "false",
            "SearchTreePreservationOrders": "false",
            "Outstanding": "false",
            "Address": config.PLANNING_ADDRESS_FILTER,
        }
        r3 = session.post(config.PLANNING_SEARCH_URL, data=form_data, timeout=15)
        r3.raise_for_status()

        return _parse_results(r3.text)

    except Exception:
        return pd.DataFrame([{
            "Info": "Could not load planning applications. Visit the portal directly.",
            "Link": config.PLANNING_BASE_URL,
        }])


def _parse_results(html):
    """Parse Wealden search results table. Returns the 5 most recent applications."""
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")

    if not table:
        return pd.DataFrame([{
            "Info": "No planning applications found for Laughton.",
            "Link": config.PLANNING_BASE_URL,
        }])

    rows = table.select("tr")[1:]  # skip header row
    if not rows:
        return pd.DataFrame([{
            "Info": "No planning applications found for Laughton.",
            "Link": config.PLANNING_BASE_URL,
        }])

    results = []
    for row in rows:
        cells = row.find_all("td")
        if len(cells) < 7:
            continue

        # Application Number (with link)
        ref_link = cells[0].find("a")
        ref_no = cells[0].get_text(strip=True)
        href = ""
        if ref_link:
            href = ref_link.get("href", "")
            if href and not href.startswith("http"):
                href = config.PLANNING_BASE_URL + href

        location = cells[2].get_text(strip=True).title()
        description = cells[3].get_text(strip=True)
        date_validated = cells[4].get_text(strip=True)
        status = cells[6].get_text(strip=True)

        results.append({
            "Reference": ref_no,
            "Location": location,
            "Description": description[:100] + ("..." if len(description) > 100 else ""),
            "Date Validated": date_validated,
            "Status": status,
            "Link": href,
        })

    # Already sorted by most recent from the portal, take top 5
    return pd.DataFrame(results[:5])
