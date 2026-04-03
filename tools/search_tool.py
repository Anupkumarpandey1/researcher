"""Search tool: Tavily primary, SerpAPI fallback."""

import os
from typing import Optional
from langchain.tools import tool
from utils.helpers import setup_logger, deduplicate_urls

logger = setup_logger("search_tool")


def _tavily_search(query: str, max_results: int) -> list[dict]:
    """Run a Tavily search and return list of {title, url} dicts."""
    from tavily import TavilyClient
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    response = client.search(query=query, max_results=max_results)
    results = []
    for r in response.get("results", []):
        results.append({"title": r.get("title", ""), "url": r.get("url", "")})
    return results


def _serpapi_search(query: str, max_results: int) -> list[dict]:
    """Run a SerpAPI search and return list of {title, url} dicts."""
    from serpapi import GoogleSearch
    params = {
        "q": query,
        "api_key": os.environ["SERPAPI_API_KEY"],
        "num": max_results,
    }
    search = GoogleSearch(params)
    results = []
    for r in search.get_dict().get("organic_results", [])[:max_results]:
        results.append({"title": r.get("title", ""), "url": r.get("link", "")})
    return results


def run_search(query: str, max_results: int = 7) -> list[dict]:
    """
    Search the web for a query.
    Returns a list of dicts with 'title' and 'url'.
    Tries Tavily first, falls back to SerpAPI.
    """
    if os.environ.get("TAVILY_API_KEY"):
        try:
            logger.info("Searching via Tavily: %s", query)
            results = _tavily_search(query, max_results)
            urls = deduplicate_urls([r["url"] for r in results])
            deduped = [r for r in results if r["url"] in urls]
            logger.info("Tavily returned %d results", len(deduped))
            return deduped
        except Exception as exc:
            logger.warning("Tavily failed (%s), trying SerpAPI", exc)

    if os.environ.get("SERPAPI_API_KEY"):
        try:
            logger.info("Searching via SerpAPI: %s", query)
            results = _serpapi_search(query, max_results)
            urls = deduplicate_urls([r["url"] for r in results])
            deduped = [r for r in results if r["url"] in urls]
            logger.info("SerpAPI returned %d results", len(deduped))
            return deduped
        except Exception as exc:
            logger.error("SerpAPI also failed: %s", exc)

    raise RuntimeError("No search API available. Set TAVILY_API_KEY or SERPAPI_API_KEY.")


@tool
def search_web(query: str) -> str:
    """Search the web for a topic and return top URLs with titles."""
    results = run_search(query)
    lines = [f"- [{r['title']}]({r['url']})" for r in results]
    return "\n".join(lines)
