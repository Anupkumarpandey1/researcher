"""Scraper tool: requests + BeautifulSoup with retry and timeout."""

import time
from typing import Optional
import requests
from bs4 import BeautifulSoup
from langchain.tools import tool
from utils.helpers import setup_logger, clean_text, truncate_to_token_limit

logger = setup_logger("scraper_tool")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    )
}
TIMEOUT = 10
MAX_RETRIES = 2
MAX_TOKENS_PER_PAGE = 1500

# Tags that typically contain main article content
CONTENT_TAGS = ["article", "main", "section", "div"]
NOISE_CLASSES = {
    "nav", "navbar", "footer", "sidebar", "advertisement",
    "ad", "cookie", "popup", "menu", "header",
}


def _extract_content(soup: BeautifulSoup) -> str:
    """Extract meaningful text, skipping nav/ads/footers."""
    # Remove noisy elements
    for tag in soup.find_all(["nav", "footer", "header", "aside", "script", "style", "noscript"]):
        tag.decompose()
    for tag in soup.find_all(class_=lambda c: c and any(n in c.lower() for n in NOISE_CLASSES)):
        tag.decompose()

    # Try article/main first
    for tag_name in ["article", "main"]:
        tag = soup.find(tag_name)
        if tag:
            return clean_text(tag.get_text(separator=" "))

    # Fallback: largest <div> by text length
    divs = soup.find_all("div")
    if divs:
        best = max(divs, key=lambda d: len(d.get_text()))
        return clean_text(best.get_text(separator=" "))

    return clean_text(soup.get_text(separator=" "))


def scrape_url(url: str) -> Optional[str]:
    """
    Scrape a single URL and return cleaned text content.
    Returns None on failure.
    """
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info("Scraping (attempt %d): %s", attempt, url)
            resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "lxml")
            content = _extract_content(soup)
            content = truncate_to_token_limit(content, MAX_TOKENS_PER_PAGE)
            if len(content) < 100:
                logger.warning("Too little content at %s", url)
                return None
            logger.info("Scraped %d chars from %s", len(content), url)
            return content
        except requests.exceptions.Timeout:
            logger.warning("Timeout on %s (attempt %d)", url, attempt)
        except requests.exceptions.HTTPError as exc:
            logger.warning("HTTP error %s for %s", exc.response.status_code, url)
            return None  # Don't retry 4xx/5xx
        except Exception as exc:
            logger.warning("Error scraping %s: %s", url, exc)
        if attempt < MAX_RETRIES:
            time.sleep(1)
    return None


@tool
def scrape_page(url: str) -> str:
    """Scrape a web page and return its main text content."""
    content = scrape_url(url)
    if content:
        return content
    return f"[Failed to scrape content from {url}]"
