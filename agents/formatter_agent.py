"""Formatter Agent: converts synthesized data into a polished Markdown report."""

from utils.helpers import setup_logger, slugify

logger = setup_logger("formatter_agent")


class FormatterAgent:
    """
    Converts structured research data into a Markdown report.
    """

    def run(self, data: dict, sources: list[dict]) -> str:
        """
        Format synthesized data as a Markdown document.

        Args:
            data: Dict from SynthesizerAgent with title, introduction, sections,
                  key_insights, conclusion.
            sources: List of {title, url} dicts for the references section.

        Returns:
            A complete Markdown string.
        """
        logger.info("FormatterAgent building Markdown report...")
        lines: list[str] = []

        title = data.get("title", "Research Report")
        introduction = data.get("introduction", "")
        sections: list[dict] = data.get("sections", [])
        key_insights: list[str] = data.get("key_insights", [])
        conclusion = data.get("conclusion", "")

        # Title
        lines.append(f"# {title}\n")

        # Table of Contents
        lines.append("## Table of Contents\n")
        toc_entries = ["Introduction"]
        for sec in sections:
            toc_entries.append(sec.get("heading", "Section"))
        if key_insights:
            toc_entries.append("Key Insights")
        toc_entries.append("Conclusion")
        toc_entries.append("References")

        for entry in toc_entries:
            anchor = slugify(entry)
            lines.append(f"- [{entry}](#{anchor})")
        lines.append("")

        # Introduction
        lines.append("## Introduction\n")
        lines.append(f"{introduction}\n")

        # Sections
        for sec in sections:
            heading = sec.get("heading", "Section")
            content = sec.get("content", "")
            lines.append(f"## {heading}\n")
            # If content has bullet-style lines, preserve them
            if isinstance(content, list):
                for item in content:
                    lines.append(f"- {item}")
                lines.append("")
            else:
                lines.append(f"{content}\n")

        # Key Insights
        if key_insights:
            lines.append("## Key Insights\n")
            for insight in key_insights:
                lines.append(f"- {insight}")
            lines.append("")

        # Conclusion
        lines.append("## Conclusion\n")
        lines.append(f"{conclusion}\n")

        # References
        lines.append("## References\n")
        for i, src in enumerate(sources, 1):
            title_text = src.get("title") or src.get("url", "")
            url = src.get("url", "")
            lines.append(f"{i}. [{title_text}]({url})")
        lines.append("")

        report = "\n".join(lines)
        logger.info("FormatterAgent produced %d chars of Markdown.", len(report))
        return report
