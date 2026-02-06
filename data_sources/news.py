import requests
from bs4 import BeautifulSoup
from datetime import datetime
import config


def fetch_local_news():
    """Fetch local news from RSS feeds using requests + BeautifulSoup."""
    all_articles = []

    for feed_info in config.NEWS_FEEDS:
        resp = requests.get(feed_info["url"], timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "xml")

        for item in soup.find_all("item")[:15]:
            title = item.find("title")
            link = item.find("link")
            pub_date = item.find("pubDate")
            description = item.find("description")

            published = ""
            if pub_date and pub_date.text:
                try:
                    dt = datetime.strptime(pub_date.text.strip(), "%a, %d %b %Y %H:%M:%S %Z")
                    published = dt.strftime("%d %b %Y, %H:%M")
                except ValueError:
                    published = pub_date.text.strip()

            all_articles.append({
                "title": title.text.strip() if title else "Untitled",
                "link": link.text.strip() if link else "",
                "published": published,
                "source": feed_info["name"],
                "summary": (description.text.strip()[:150] if description else ""),
            })

    all_articles.sort(key=lambda x: x["published"], reverse=True)
    return all_articles[:20]
