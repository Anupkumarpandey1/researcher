"""Synthesizer Agent: uses Gemini 2.5 Flash to merge scraped content into a clean summary."""

import os
import json
import re
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from utils.helpers import setup_logger, count_tokens, truncate_to_token_limit

logger = setup_logger("synthesizer_agent")

SYSTEM_PROMPT = """You are a professional research analyst.
You will receive raw text scraped from multiple web pages about a topic.
Your job is to:
1. Remove duplicate and redundant information.
2. Synthesize the key facts, trends, and insights.
3. Organize the content into clear thematic sections.
4. Write in a factual, neutral, and professional tone.
5. Return ONLY valid JSON (no markdown fences) with these exact keys:
   - title (string)
   - introduction (string)
   - sections (list of objects with "heading" and "content" keys)
   - key_insights (list of strings)
   - conclusion (string)
Do NOT invent facts. Only use information present in the provided content."""

# Gemini 2.5 Flash supports up to 1M tokens — we stay conservative
MAX_INPUT_TOKENS = 30000


class SynthesizerAgent:
    """
    Combines scraped page content using Gemini 2.5 Flash and returns structured data.
    """

    def __init__(self, model: str = "gemini-2.5-flash", temperature: float = 0.2):
        self.llm = ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
            google_api_key=os.environ["GOOGLE_API_KEY"],
            convert_system_message_to_human=True,  # Gemini requires this
        )

    def _build_context(self, topic: str, pages: list[dict]) -> str:
        """Concatenate page content, respecting token budget."""
        lines = [f"RESEARCH TOPIC: {topic}\n"]
        budget = MAX_INPUT_TOKENS - count_tokens(SYSTEM_PROMPT) - 500
        used = count_tokens(lines[0])

        for page in pages:
            header = f"\n--- SOURCE: {page['title']} ({page['url']}) ---\n"
            body = page["content"]
            chunk_tokens = count_tokens(header + body)
            if used + chunk_tokens > budget:
                remaining = budget - used - count_tokens(header) - 50
                if remaining > 200:
                    body = truncate_to_token_limit(body, remaining)
                    lines.append(header + body)
                    used += count_tokens(header + body)
                break
            lines.append(header + body)
            used += chunk_tokens

        logger.info("Synthesizer context: ~%d tokens from %d pages", used, len(pages))
        return "".join(lines)

    def run(self, topic: str, pages: list[dict]) -> dict:
        """
        Synthesize scraped pages into structured research data.

        Args:
            topic: The research topic.
            pages: List of {title, url, content} dicts.

        Returns:
            Dict with keys: title, introduction, sections, key_insights, conclusion.
        """
        if not pages:
            raise ValueError("No scraped pages provided to SynthesizerAgent.")

        context = self._build_context(topic, pages)
        logger.info("SynthesizerAgent calling Gemini 2.5 Flash...")

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=context),
        ]

        response = self.llm.invoke(messages)
        raw = response.content.strip()

        # Strip markdown code fences if model wraps output anyway
        match = re.search(r"```(?:json)?\s*([\s\S]+?)```", raw)
        if match:
            raw = match.group(1).strip()

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("Gemini did not return valid JSON — wrapping as plain text.")
            data = {
                "title": topic,
                "introduction": raw[:500],
                "sections": [{"heading": "Summary", "content": raw}],
                "key_insights": [],
                "conclusion": "",
            }

        logger.info("SynthesizerAgent complete.")
        return data
