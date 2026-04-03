# Deployment Guide — AI Research Agent

Deploy for **free** in under 10 minutes using Streamlit Community Cloud.
No credit card. No server. No Docker.

---

## Prerequisites

- A GitHub account (free) → https://github.com
- Your API keys ready:
  - **Google Gemini** → https://aistudio.google.com/app/apikey
  - **Tavily** → https://app.tavily.com (free tier: 1000 searches/month)

---

## Step 1 — Push your code to GitHub

Open a terminal in the `multi_agent_researcher/` folder and run:

```bash
git init
git add .
git commit -m "Initial commit — AI Research Agent"
```

Create a new **public** repository on GitHub:
1. Go to https://github.com/new
2. Name it `ai-research-agent`
3. Leave it **Public** (required for free Streamlit Cloud)
4. Click **Create repository**

Then push:

```bash
git remote add origin https://github.com/YOUR_USERNAME/ai-research-agent.git
git branch -M main
git push -u origin main
```

> Replace `YOUR_USERNAME` with your actual GitHub username.

---

## Step 2 — Sign up for Streamlit Community Cloud

1. Go to → https://share.streamlit.io
2. Click **Sign up** and log in with your GitHub account
3. Authorize Streamlit to access your repositories

---

## Step 3 — Deploy the app

1. Click **New app** (top right)
2. Fill in the form:

| Field | Value |
|---|---|
| Repository | `YOUR_USERNAME/ai-research-agent` |
| Branch | `main` |
| Main file path | `app.py` |

3. Click **Deploy!**

Streamlit will install your `requirements.txt` automatically.
First deploy takes ~3–5 minutes.

---

## Step 4 — Add your API keys (Secrets)

This is the most important step. Never put real keys in code.

1. In your deployed app dashboard, click **⋮ (three dots)** → **Settings**
2. Click the **Secrets** tab
3. Paste this (replace with your real keys):

```toml
GOOGLE_API_KEY = "AIzaSyDw_CrUR6k4V_3-vgrIeA_ZHH3xnljRHsw"
TAVILY_API_KEY = "tvly-your-key-here"
SERPAPI_API_KEY = ""
```

4. Click **Save**
5. The app will automatically reboot with the secrets injected

---

## Step 5 — Open your live app

Your app is now live at:

```
https://YOUR_USERNAME-ai-research-agent-app-XXXX.streamlit.app
```

Streamlit shows the exact URL in your dashboard. Share it with anyone.

---

## How secrets work (local vs cloud)

| Environment | How keys are loaded |
|---|---|
| Local dev | `.env` file via `python-dotenv` |
| Streamlit Cloud | `st.secrets` (set in dashboard) |

The app handles both automatically — no code changes needed.

---

## Updating the app

Any `git push` to `main` triggers an automatic redeploy:

```bash
# make your changes, then:
git add .
git commit -m "Update: improved UI"
git push
```

Streamlit Cloud picks it up within ~30 seconds.

---

## Troubleshooting

**App crashes on startup**
- Check the logs in the Streamlit Cloud dashboard (click **Manage app** → **Logs**)
- Most common cause: missing secret key

**"Search failed" error**
- Your `TAVILY_API_KEY` is missing or invalid
- Get a free key at https://app.tavily.com

**"Synthesis failed" error**
- Your `GOOGLE_API_KEY` is missing or invalid
- Get a free key at https://aistudio.google.com/app/apikey
- Gemini 2.5 Flash has a generous free tier (15 RPM, 1M tokens/day)

**Slow first load**
- Normal — Streamlit Cloud spins down free apps after inactivity
- First request after sleep takes ~10–15 seconds to wake up

**`faiss-cpu` install fails**
- This is fine — FAISS is optional. The app works without it.
- The FAISS checkbox in the sidebar will gracefully fall back.

---

## Free tier limits

| Service | Free Limit |
|---|---|
| Streamlit Cloud | Unlimited public apps |
| Gemini 2.5 Flash | 15 req/min · 1M tokens/day |
| Tavily | 1,000 searches/month |

All sufficient for personal use and demos.

---

## Alternative: Deploy on Hugging Face Spaces (also free)

1. Go to → https://huggingface.co/new-space
2. Choose **Streamlit** as the SDK
3. Upload your files or connect your GitHub repo
4. Add secrets under **Settings → Repository secrets**
5. Set `app_file = app.py` in `README.md` front-matter

Hugging Face Spaces never sleeps (unlike Streamlit free tier).

---

## File checklist before deploying

```
multi_agent_researcher/
├── app.py                    ✅ main entry point
├── requirements.txt          ✅ pinned dependencies
├── .streamlit/
│   └── config.toml           ✅ theme + server config
├── .gitignore                ✅ excludes .env and __pycache__
├── agents/                   ✅
├── tools/                    ✅
└── utils/                    ✅
```

The `.env` file is excluded by `.gitignore` — your real keys stay local only.
