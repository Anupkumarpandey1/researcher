"""
Multi-Agent Web Researcher
Usage: python main.py "Your research topic here"
"""

import sys
import os
import argparse
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Ensure the project root is always on sys.path so sub-packages resolve correctly
_ROOT = Path(__file__).parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

# Load .env before importing agents (they read env vars at import time)
load_dotenv(_ROOT / ".env")

from agents.search_agent import SearchAgent
from agents.scraper_agent import ScraperAgent
from agents.synthesizer_agent import SynthesizerAgent
from agents.formatter_agent import FormatterAgent
from utils.helpers import setup_logger

logger = setup_logger("main")


def run_pipeline(topic: str, output_file: Optional[str] = None, use_vector_store: bool = False) -> str:
    """
    Orchestrate all four agents and return the final Markdown report.

    Args:
        topic: The research topic.
        output_file: Optional path to save the report.
        use_vector_store: Whether to use FAISS for better synthesis (bonus).

    Returns:
        Markdown report as a string.
    """
    logger.info("=" * 60)
    logger.info("Starting Multi-Agent Web Researcher")
    logger.info("Topic: %s", topic)
    logger.info("=" * 60)

    # Step 1 — Search
    logger.info("[1/4] Search Agent")
    search_agent = SearchAgent(max_results=7)
    search_results = search_agent.run(topic)

    if not search_results:
        raise RuntimeError("Search returned no results. Check your API keys.")

    # Step 2 — Scrape
    logger.info("[2/4] Scraper Agent")
    scraper_agent = ScraperAgent(max_workers=5)
    pages = scraper_agent.run(search_results)

    if not pages:
        raise RuntimeError("All pages failed to scrape. Check network or URLs.")

    # Optional: vector store retrieval for better synthesis
    if use_vector_store:
        pages = _vector_store_retrieval(topic, pages)

    # Step 3 — Synthesize
    logger.info("[3/4] Synthesizer Agent")
    synthesizer_agent = SynthesizerAgent()
    structured_data = synthesizer_agent.run(topic, pages)

    # Step 4 — Format
    logger.info("[4/4] Formatter Agent")
    formatter_agent = FormatterAgent()
    report = formatter_agent.run(structured_data, search_results)

    # Save or print
    if output_file:
        Path(output_file).write_text(report, encoding="utf-8")
        logger.info("Report saved to: %s", output_file)
    else:
        print("\n" + "=" * 60)
        print(report)
        print("=" * 60)

    logger.info("Pipeline complete.")
    return report


def _vector_store_retrieval(topic: str, pages: list[dict]) -> list[dict]:
    """
    Use FAISS + Google embeddings to retrieve the most relevant chunks.
    Falls back to original pages if unavailable.
    """
    try:
        from langchain_community.vectorstores import FAISS
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        from langchain.schema import Document

        logger.info("Building FAISS vector store for better retrieval...")
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        docs = []
        for page in pages:
            chunks = splitter.split_text(page["content"])
            for chunk in chunks:
                docs.append(Document(
                    page_content=chunk,
                    metadata={"title": page["title"], "url": page["url"]},
                ))

        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=os.environ["GOOGLE_API_KEY"],
        )
        store = FAISS.from_documents(docs, embeddings)
        relevant = store.similarity_search(topic, k=20)

        # Rebuild pages from retrieved chunks
        url_to_page: dict[str, dict] = {}
        for doc in relevant:
            url = doc.metadata["url"]
            if url not in url_to_page:
                url_to_page[url] = {
                    "title": doc.metadata["title"],
                    "url": url,
                    "content": doc.page_content,
                }
            else:
                url_to_page[url]["content"] += " " + doc.page_content

        logger.info("FAISS retrieved %d relevant chunks from %d sources", len(relevant), len(url_to_page))
        return list(url_to_page.values())

    except Exception as exc:
        logger.warning("FAISS retrieval failed (%s), using raw pages.", exc)
        return pages


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Multi-Agent Web Researcher — generates a Markdown research report."
    )
    parser.add_argument("topic", help="Research topic or question")
    parser.add_argument(
        "--output", "-o",
        help="Save report to this file (default: print to stdout)",
        default=None,
    )
    parser.add_argument(
        "--vector-store",
        action="store_true",
        help="Use FAISS vector store for better synthesis (requires Google embeddings)",
    )
    args = parser.parse_args()

    try:
        run_pipeline(
            topic=args.topic,
            output_file=args.output,
            use_vector_store=args.vector_store,
        )
    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
        sys.exit(0)
    except Exception as exc:
        logger.error("Pipeline failed: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
