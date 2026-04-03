"""
Multi-Agent Web Researcher — Beautiful Streamlit Frontend
"""

import sys
import os
import time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # works locally; no-op on Streamlit Cloud

_ROOT = Path(__file__).parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import streamlit as st

# ── Inject Streamlit Cloud secrets into env vars ──────────────────────────────
# On Streamlit Cloud, secrets live in st.secrets, not .env
for _k in ("GOOGLE_API_KEY", "TAVILY_API_KEY", "SERPAPI_API_KEY"):
    if _k not in os.environ:
        try:
            os.environ[_k] = st.secrets[_k]
        except (KeyError, FileNotFoundError):
            pass  # key not set — will surface as a clear error when used

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Dark gradient background */
.stApp { background: linear-gradient(135deg, #0f0c29, #302b63, #24243e); }

/* Hide default streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }

/* ── Hero ── */
.hero {
    text-align: center;
    padding: 3rem 1rem 2rem;
}
.hero h1 {
    font-size: 3rem; font-weight: 700;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: .4rem;
}
.hero p { color: #94a3b8; font-size: 1.1rem; margin: 0; }

/* ── Search bar ── */
.search-wrap { max-width: 720px; margin: 0 auto 2rem; }

/* ── Agent pipeline cards ── */
.pipeline {
    display: flex; gap: 1rem; justify-content: center;
    flex-wrap: wrap; margin: 1.5rem 0;
}
.agent-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px; padding: 1.2rem 1.5rem;
    min-width: 160px; text-align: center;
    transition: all .3s ease;
}
.agent-card.active {
    border-color: #a78bfa;
    background: rgba(167,139,250,0.15);
    box-shadow: 0 0 24px rgba(167,139,250,0.3);
}
.agent-card.done {
    border-color: #34d399;
    background: rgba(52,211,153,0.1);
}
.agent-card.error {
    border-color: #f87171;
    background: rgba(248,113,113,0.1);
}
.agent-icon { font-size: 2rem; margin-bottom: .4rem; }
.agent-name { color: #e2e8f0; font-weight: 600; font-size: .9rem; }
.agent-status { color: #94a3b8; font-size: .75rem; margin-top: .2rem; }

/* ── Source cards ── */
.source-grid { display: flex; flex-wrap: wrap; gap: .75rem; margin: 1rem 0; }
.source-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px; padding: .8rem 1rem;
    flex: 1 1 280px; max-width: 340px;
    transition: border-color .2s;
}
.source-card:hover { border-color: #60a5fa; }
.source-card a { color: #60a5fa; text-decoration: none; font-weight: 500; font-size: .85rem; }
.source-card .domain { color: #64748b; font-size: .75rem; margin-top: .3rem; }
.source-card.scraped { border-left: 3px solid #34d399; }
.source-card.failed  { border-left: 3px solid #f87171; opacity: .6; }

/* ── Stat pills ── */
.stats { display: flex; gap: .75rem; flex-wrap: wrap; margin: 1rem 0; }
.stat-pill {
    background: rgba(255,255,255,0.07);
    border-radius: 999px; padding: .4rem 1rem;
    color: #e2e8f0; font-size: .85rem; font-weight: 500;
}
.stat-pill span { color: #a78bfa; font-weight: 700; }

/* ── Log terminal ── */
.log-box {
    background: #0d1117; border: 1px solid #30363d;
    border-radius: 12px; padding: 1rem 1.2rem;
    font-family: 'Courier New', monospace; font-size: .8rem;
    color: #7ee787; max-height: 220px; overflow-y: auto;
    line-height: 1.6;
}
.log-box .ts { color: #484f58; }
.log-box .info { color: #7ee787; }
.log-box .warn { color: #e3b341; }
.log-box .err  { color: #f85149; }

/* ── Report viewer ── */
.report-container {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 20px; padding: 2.5rem 3rem;
    color: #e2e8f0; line-height: 1.8;
}
.report-container h1 {
    font-size: 2rem; font-weight: 700;
    background: linear-gradient(90deg, #a78bfa, #60a5fa);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    border-bottom: 1px solid rgba(255,255,255,0.1);
    padding-bottom: .75rem; margin-bottom: 1.5rem;
}
.report-container h2 {
    color: #a78bfa; font-size: 1.25rem; font-weight: 600;
    margin-top: 2rem; margin-bottom: .75rem;
}
.report-container li { margin-bottom: .4rem; color: #cbd5e1; }
.report-container a { color: #60a5fa; }
.report-container blockquote {
    border-left: 3px solid #a78bfa;
    padding-left: 1rem; color: #94a3b8; font-style: italic;
}

/* ── Insight chips ── */
.insight-grid { display: flex; flex-wrap: wrap; gap: .6rem; margin: .75rem 0; }
.insight-chip {
    background: linear-gradient(135deg, rgba(167,139,250,0.2), rgba(96,165,250,0.2));
    border: 1px solid rgba(167,139,250,0.3);
    border-radius: 999px; padding: .35rem .9rem;
    color: #e2e8f0; font-size: .82rem;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: rgba(15,12,41,0.95) !important;
    border-right: 1px solid rgba(255,255,255,0.08);
}
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #2563eb) !important;
    color: white !important; border: none !important;
    border-radius: 12px !important; font-weight: 600 !important;
    padding: .6rem 2rem !important; font-size: 1rem !important;
    transition: opacity .2s !important;
}
.stButton > button:hover { opacity: .85 !important; }

/* ── Input ── */
.stTextInput > div > div > input {
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 12px !important; color: #e2e8f0 !important;
    font-size: 1rem !important; padding: .75rem 1rem !important;
}

/* ── Progress bar ── */
.stProgress > div > div > div { background: linear-gradient(90deg, #7c3aed, #2563eb) !important; }

/* ── Divider ── */
hr { border-color: rgba(255,255,255,0.08) !important; }

/* ── Section label ── */
.section-label {
    color: #64748b; font-size: .75rem; font-weight: 600;
    text-transform: uppercase; letter-spacing: .1em;
    margin-bottom: .5rem;
}
</style>
""", unsafe_allow_html=True)

# ── Helper: render agent pipeline cards ──────────────────────────────────────
def render_pipeline(states: dict) -> str:
    """Return HTML for the 4-agent pipeline status bar."""
    agents = [
        ("🔍", "Search Agent",     "Finds relevant URLs",        "search"),
        ("🕷️", "Scraper Agent",    "Extracts page content",      "scraper"),
        ("🧠", "Synthesizer Agent","Gemini 2.5 Flash analysis",  "synthesizer"),
        ("📄", "Formatter Agent",  "Builds Markdown report",     "formatter"),
    ]
    cards = ""
    for icon, name, desc, key in agents:
        state = states.get(key, "idle")
        css = {"idle": "", "active": "active", "done": "done", "error": "error"}.get(state, "")
        status_text = {
            "idle":   "Waiting...",
            "active": "⚡ Running",
            "done":   "✅ Complete",
            "error":  "❌ Failed",
        }.get(state, "")
        cards += f"""
        <div class="agent-card {css}">
            <div class="agent-icon">{icon}</div>
            <div class="agent-name">{name}</div>
            <div class="agent-status">{status_text}</div>
        </div>"""
    return f'<div class="pipeline">{cards}</div>'


def render_sources(results: list[dict], scraped_urls: set) -> str:
    """Render source cards showing scrape status."""
    cards = ""
    for r in results:
        url = r.get("url", "")
        title = r.get("title", url)[:60] + ("…" if len(r.get("title", "")) > 60 else "")
        try:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc.replace("www.", "")
        except Exception:
            domain = url
        status_cls = "scraped" if url in scraped_urls else "failed"
        badge = "✅ Scraped" if url in scraped_urls else "⚠️ Failed"
        cards += f"""
        <div class="source-card {status_cls}">
            <a href="{url}" target="_blank">🔗 {title}</a>
            <div class="domain">{domain} &nbsp;·&nbsp; {badge}</div>
        </div>"""
    return f'<div class="source-grid">{cards}</div>'


def render_stats(n_sources: int, n_scraped: int, n_tokens: int, elapsed: float) -> str:
    return f"""
    <div class="stats">
        <div class="stat-pill">Sources found: <span>{n_sources}</span></div>
        <div class="stat-pill">Pages scraped: <span>{n_scraped}</span></div>
        <div class="stat-pill">~Tokens processed: <span>{n_tokens:,}</span></div>
        <div class="stat-pill">Time elapsed: <span>{elapsed:.1f}s</span></div>
    </div>"""


def render_insights(insights: list[str]) -> str:
    chips = "".join(f'<div class="insight-chip">💡 {i}</div>' for i in insights)
    return f'<div class="insight-grid">{chips}</div>'


def log_line(logs: list, level: str, msg: str) -> list:
    ts = time.strftime("%H:%M:%S")
    logs.append(f'<span class="ts">[{ts}]</span> <span class="{level}">{msg}</span>')
    return logs


def render_log(logs: list) -> str:
    body = "<br>".join(logs[-30:])  # last 30 lines
    return f'<div class="log-box">{body}</div>'

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("---")
    max_results = st.slider("Max search results", 3, 10, 7,
                            help="How many URLs the Search Agent will find")
    use_vector = st.checkbox("🧬 FAISS vector retrieval",
                             help="Use Google embeddings for smarter synthesis")
    st.markdown("---")
    st.markdown("### 🤖 Agent Stack")
    st.markdown("""
- 🔍 **Search** — Tavily API
- 🕷️ **Scraper** — BeautifulSoup
- 🧠 **Synthesizer** — Gemini 2.5 Flash
- 📄 **Formatter** — Markdown engine
    """)
    st.markdown("---")
    st.markdown("### 📥 Export")
    st.caption("Use the Download buttons in the report panel.")
    st.markdown("---")
    st.caption("Multi-Agent Web Researcher v2.0")

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🧠 AI Research Agent</h1>
    <p>Multi-agent system powered by Gemini 2.5 Flash · Tavily · LangChain</p>
</div>
""", unsafe_allow_html=True)

# ── Search input ──────────────────────────────────────────────────────────────
col_inp, col_btn = st.columns([5, 1])
with col_inp:
    topic = st.text_input(
        "", placeholder="Enter any research topic — e.g. 'Impact of AI on Healthcare 2025'",
        label_visibility="collapsed"
    )
with col_btn:
    st.markdown("<div style='padding-top:4px'>", unsafe_allow_html=True)
    run_btn = st.button("Research →", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ── Example topics ────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; color:#475569; font-size:.82rem; margin-bottom:2rem;">
Try: &nbsp;
<code style="background:rgba(255,255,255,0.07);padding:2px 8px;border-radius:6px">Quantum Computing 2025</code> &nbsp;
<code style="background:rgba(255,255,255,0.07);padding:2px 8px;border-radius:6px">Climate Change Solutions</code> &nbsp;
<code style="background:rgba(255,255,255,0.07);padding:2px 8px;border-radius:6px">Future of Electric Vehicles</code>
</div>
""", unsafe_allow_html=True)

# ── Main pipeline ─────────────────────────────────────────────────────────────
if run_btn and topic.strip():
    from agents.search_agent import SearchAgent
    from agents.scraper_agent import ScraperAgent
    from agents.synthesizer_agent import SynthesizerAgent
    from agents.formatter_agent import FormatterAgent
    from utils.helpers import count_tokens

    t_start = time.time()
    logs: list[str] = []
    pipeline_states = {"search": "idle", "scraper": "idle", "synthesizer": "idle", "formatter": "idle"}

    # ── Persistent UI slots ──
    pipeline_slot  = st.empty()
    progress_bar   = st.progress(0, text="Initializing pipeline…")
    log_slot       = st.empty()
    sources_slot   = st.empty()
    stats_slot     = st.empty()

    def refresh_pipeline():
        pipeline_slot.markdown(render_pipeline(pipeline_states), unsafe_allow_html=True)

    def refresh_log():
        log_slot.markdown(render_log(logs), unsafe_allow_html=True)

    refresh_pipeline()
    logs = log_line(logs, "info", f"Pipeline started for topic: <b>{topic}</b>")
    refresh_log()

    # ════════════════════════════════════════════════════════
    # STEP 1 — SEARCH
    # ════════════════════════════════════════════════════════
    pipeline_states["search"] = "active"
    refresh_pipeline()
    progress_bar.progress(5, text="🔍 Search Agent — finding relevant sources…")
    logs = log_line(logs, "info", "SearchAgent: querying Tavily API…")
    refresh_log()

    try:
        search_agent = SearchAgent(max_results=max_results)
        search_results = search_agent.run(topic)
        pipeline_states["search"] = "done"
        logs = log_line(logs, "info", f"SearchAgent: found {len(search_results)} unique URLs")
        refresh_log()
    except Exception as e:
        pipeline_states["search"] = "error"
        refresh_pipeline()
        logs = log_line(logs, "err", f"SearchAgent failed: {e}")
        refresh_log()
        st.error(f"Search failed: {e}")
        st.stop()

    refresh_pipeline()
    progress_bar.progress(20, text="🔍 Search complete — found sources")

    # Show discovered sources immediately
    sources_slot.markdown(
        "<div class='section-label'>📡 Discovered Sources</div>" +
        render_sources(search_results, set()),
        unsafe_allow_html=True
    )

    # ════════════════════════════════════════════════════════
    # STEP 2 — SCRAPE
    # ════════════════════════════════════════════════════════
    pipeline_states["scraper"] = "active"
    refresh_pipeline()
    progress_bar.progress(25, text="🕷️ Scraper Agent — extracting page content in parallel…")
    logs = log_line(logs, "info", f"ScraperAgent: scraping {len(search_results)} URLs with 5 workers…")
    refresh_log()

    scraper_agent = ScraperAgent(max_workers=5)
    pages = scraper_agent.run(search_results)

    scraped_urls = {p["url"] for p in pages}
    failed_count = len(search_results) - len(pages)

    for r in search_results:
        if r["url"] in scraped_urls:
            logs = log_line(logs, "info", f"✅ Scraped: {r['url'][:70]}")
        else:
            logs = log_line(logs, "warn", f"⚠️  Failed: {r['url'][:70]}")
    refresh_log()

    # Update source cards with scrape status
    sources_slot.markdown(
        "<div class='section-label'>📡 Sources — Scrape Results</div>" +
        render_sources(search_results, scraped_urls),
        unsafe_allow_html=True
    )

    if not pages:
        pipeline_states["scraper"] = "error"
        refresh_pipeline()
        st.error("All pages failed to scrape. Check your network or Tavily results.")
        st.stop()

    pipeline_states["scraper"] = "done"
    refresh_pipeline()
    progress_bar.progress(50, text="🕷️ Scraping complete")
    logs = log_line(logs, "info", f"ScraperAgent: {len(pages)}/{len(search_results)} pages OK, {failed_count} failed")
    refresh_log()

    # ════════════════════════════════════════════════════════
    # STEP 3 — VECTOR STORE (optional)
    # ════════════════════════════════════════════════════════
    if use_vector:
        logs = log_line(logs, "info", "Building FAISS vector store with Google embeddings…")
        refresh_log()
        progress_bar.progress(55, text="🧬 Building vector store…")
        try:
            from main import _vector_store_retrieval
            pages = _vector_store_retrieval(topic, pages)
            logs = log_line(logs, "info", f"FAISS: retrieved {len(pages)} relevant chunks")
            refresh_log()
        except Exception as e:
            logs = log_line(logs, "warn", f"FAISS skipped: {e}")
            refresh_log()

    # ════════════════════════════════════════════════════════
    # STEP 4 — SYNTHESIZE
    # ════════════════════════════════════════════════════════
    pipeline_states["synthesizer"] = "active"
    refresh_pipeline()
    total_tokens = sum(count_tokens(p["content"]) for p in pages)
    progress_bar.progress(60, text="🧠 Synthesizer Agent — Gemini 2.5 Flash analyzing content…")
    logs = log_line(logs, "info", f"SynthesizerAgent: sending ~{total_tokens:,} tokens to Gemini 2.5 Flash…")
    refresh_log()

    try:
        synth = SynthesizerAgent()
        structured_data = synth.run(topic, pages)
        pipeline_states["synthesizer"] = "done"
        logs = log_line(logs, "info", f"SynthesizerAgent: synthesis complete — {len(structured_data.get('sections', []))} sections generated")
        refresh_log()
    except Exception as e:
        pipeline_states["synthesizer"] = "error"
        refresh_pipeline()
        logs = log_line(logs, "err", f"SynthesizerAgent failed: {e}")
        refresh_log()
        st.error(f"Synthesis failed: {e}")
        st.stop()

    refresh_pipeline()
    progress_bar.progress(85, text="🧠 Synthesis complete")

    # ════════════════════════════════════════════════════════
    # STEP 5 — FORMAT
    # ════════════════════════════════════════════════════════
    pipeline_states["formatter"] = "active"
    refresh_pipeline()
    progress_bar.progress(90, text="📄 Formatter Agent — building Markdown report…")
    logs = log_line(logs, "info", "FormatterAgent: rendering Markdown…")
    refresh_log()

    formatter = FormatterAgent()
    report = formatter.run(structured_data, search_results)

    pipeline_states["formatter"] = "done"
    refresh_pipeline()
    progress_bar.progress(100, text="✅ Report ready!")
    logs = log_line(logs, "info", f"FormatterAgent: report complete — {len(report):,} characters")
    refresh_log()

    elapsed = time.time() - t_start
    logs = log_line(logs, "info", f"Pipeline finished in {elapsed:.1f}s")
    refresh_log()

    # (disk save removed — use Download buttons below)

    # ── Stats bar ──
    stats_slot.markdown(
        render_stats(len(search_results), len(pages), total_tokens, elapsed),
        unsafe_allow_html=True
    )

    st.markdown("---")

    # ════════════════════════════════════════════════════════
    # REPORT DISPLAY
    # ════════════════════════════════════════════════════════
    rep_col, meta_col = st.columns([3, 1])

    with meta_col:
        st.markdown("### 📥 Export")
        st.download_button(
            label="⬇️ Download .md",
            data=report,
            file_name=f"{topic[:40].replace(' ', '_')}_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
        st.download_button(
            label="📋 Copy as Text",
            data=report,
            file_name="report.txt",
            mime="text/plain",
            use_container_width=True,
        )

        st.markdown("### 📊 Report Stats")
        sections = structured_data.get("sections", [])
        insights = structured_data.get("key_insights", [])
        st.markdown(f"""
<div class="stats" style="flex-direction:column; gap:.5rem;">
  <div class="stat-pill">Sections: <span>{len(sections)}</span></div>
  <div class="stat-pill">Key insights: <span>{len(insights)}</span></div>
  <div class="stat-pill">Sources: <span>{len(search_results)}</span></div>
  <div class="stat-pill">Words: <span>{len(report.split()):,}</span></div>
</div>""", unsafe_allow_html=True)

        if insights:
            st.markdown("### 💡 Key Insights")
            st.markdown(render_insights(insights), unsafe_allow_html=True)

        st.markdown("### 🔗 Sources")
        for i, r in enumerate(search_results, 1):
            url = r.get("url", "")
            title = r.get("title", url)[:45]
            badge = "🟢" if url in scraped_urls else "🔴"
            st.markdown(
                f'{badge} <a href="{url}" target="_blank" style="color:#60a5fa;font-size:.8rem">{i}. {title}</a>',
                unsafe_allow_html=True
            )

    with rep_col:
        st.markdown("### 📑 Research Report")
        # Render inside styled container using native markdown (best fidelity)
        with st.container():
            st.markdown(
                '<div class="report-container">',
                unsafe_allow_html=True,
            )
            st.markdown(report)
            st.markdown("</div>", unsafe_allow_html=True)

elif run_btn:
    st.warning("Please enter a research topic first.")
