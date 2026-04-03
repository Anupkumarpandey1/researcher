# Multi-Agent Web Researcher

A production-ready multi-agent system built with LangChain that researches any topic and generates a structured Markdown report.

## Architecture

```
SearchAgent → ScraperAgent → SynthesizerAgent → FormatterAgent
   (Tavily)    (BS4 + threads)   (GPT-4o)         (Markdown)
```

| Agent | Responsibility |
|---|---|
| SearchAgent | Finds top 5–8 URLs via Tavily (SerpAPI fallback) |
| ScraperAgent | Parallel scraping with BeautifulSoup, retry logic |
| SynthesizerAgent | GPT-4o merges content into structured JSON |
| FormatterAgent | Converts JSON to polished Markdown report |

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API keys

```bash
cp .env.example .env
```

Edit `.env`:

```
OPENAI_API_KEY=sk-...
TAVILY_API_KEY=tvly-...
SERPAPI_API_KEY=...   # optional fallback
```

Get your keys:
- OpenAI: https://platform.openai.com/api-keys
- Tavily: https://app.tavily.com (free tier available)
- SerpAPI: https://serpapi.com (optional)

## Usage

### CLI

```bash
# Print report to terminal
python main.py "Impact of AI on Healthcare 2025"

# Save to file
python main.py "Quantum Computing trends" --output report.md

# Use FAISS vector store for better synthesis
python main.py "Climate change solutions" --vector-store --output report.md
```

### Streamlit UI

```bash
streamlit run app.py
```

## Example Output

```markdown
# Impact of AI on Healthcare (2025)

## Table of Contents
- [Introduction](#introduction)
- [Key Trends](#key-trends)
- [Applications](#applications)
- [Challenges](#challenges)
- [Key Insights](#key-insights)
- [Conclusion](#conclusion)
- [References](#references)

## Introduction
Artificial intelligence is rapidly transforming healthcare...

## Key Trends
AI diagnostics are improving accuracy in radiology by up to 94%...

## Key Insights
- AI diagnostics improving accuracy
- Personalized medicine growing
- Drug discovery timelines shrinking

## Conclusion
AI is transforming healthcare by enabling faster diagnosis...

## References
1. [Nature Medicine — AI in Diagnostics](https://...)
```

## Project Structure

```
multi_agent_researcher/
├── agents/
│   ├── search_agent.py       # URL discovery
│   ├── scraper_agent.py      # Parallel web scraping
│   ├── synthesizer_agent.py  # LLM synthesis
│   └── formatter_agent.py    # Markdown formatting
├── tools/
│   ├── search_tool.py        # Tavily/SerpAPI wrapper
│   └── scraper_tool.py       # requests + BeautifulSoup
├── utils/
│   └── helpers.py            # Logging, token counting, text utils
├── main.py                   # CLI entry point + pipeline orchestrator
├── app.py                    # Streamlit UI
├── requirements.txt
└── .env.example
```

## Features

- Parallel scraping via `ThreadPoolExecutor`
- Retry mechanism with configurable attempts
- Token-aware context building (stays within GPT limits)
- URL deduplication
- FAISS vector store for semantic retrieval (optional)
- Streamlit UI with download button
- Graceful error handling throughout
