"""Search Agent: finds top URLs for a given research topic."""

from typing import Optional
from tools.search_tool import run_search
from utils.helpers import setup_logger, deduplicate_urls

logger = setup_logger("search_agent")


class SearchAgent:
    """
    Responsible for discovering relevant URLs for a research topic.
    Returns a list of {title, url} dicts.
    """

    def __init__(self, max_results: int = 7):
        self.max_results = max_results

    def run(self, topic: str) -> list[dict]:
        """
        Search for the topic and return deduplicated results.

        Args:
            topic: The research topic or query string.

        Returns:
            List of dicts with 'title' and 'url' keys.
        """
        logger.info("SearchAgent starting for topic: %s", topic)
        try:
            results = run_search(topic, max_results=self.max_results)
        except Exception as exc:
            logger.error("SearchAgent failed: %s", exc)
            raise

        # Extra dedup pass
        seen_urls = set()
        deduped = []
        for r in results:
            url = r.get("url", "").rstrip("/").lower()
            if url and url not in seen_urls:
                seen_urls.add(url)
                deduped.append(r)

        logger.info("SearchAgent found %d unique URLs", len(deduped))
        return deduped
