"""Scraper Agent: parallel scraping of URLs using ThreadPoolExecutor."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional
from tools.scraper_tool import scrape_url
from utils.helpers import setup_logger

logger = setup_logger("scraper_agent")

MAX_WORKERS = 5


class ScraperAgent:
    """
    Scrapes a list of URLs in parallel and returns structured page data.
    """

    def __init__(self, max_workers: int = MAX_WORKERS):
        self.max_workers = max_workers

    def run(self, search_results: list[dict]) -> list[dict]:
        """
        Scrape all URLs in parallel.

        Args:
            search_results: List of {title, url} dicts from SearchAgent.

        Returns:
            List of {title, url, content} dicts. Pages that fail are excluded.
        """
        logger.info("ScraperAgent scraping %d URLs", len(search_results))
        scraped: list[dict] = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_result = {
                executor.submit(scrape_url, r["url"]): r
                for r in search_results
            }
            for future in as_completed(future_to_result):
                source = future_to_result[future]
                try:
                    content = future.result()
                    if content:
                        scraped.append({
                            "title": source.get("title", ""),
                            "url": source.get("url", ""),
                            "content": content,
                        })
                        logger.info("Scraped OK: %s", source["url"])
                    else:
                        logger.warning("No content: %s", source["url"])
                except Exception as exc:
                    logger.error("Scrape error for %s: %s", source["url"], exc)

        logger.info("ScraperAgent finished: %d/%d pages scraped", len(scraped), len(search_results))
        return scraped
