# Multi-Agent Research & Report Assistant

A small pipeline of three cooperating AI agents:

1. **Researcher** — generates search queries and pulls results from the web
2. **Summarizer** — condenses raw findings into structured notes
3. **Writer** — turns those notes into a polished, formatted report

Built with the [Groq API](https://console.groq.com) (fast, free-tier LLM inference
running Llama 3.3 70B) and free DuckDuckGo search via `ddgs`. No paid API keys required.

## Setup

1. Get a free API key at https://console.groq.com/keys
2. Set it as an environment variable named `GROQ_API_KEY`
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `python app.py`

## Deploying on Render

- Build command: `pip install -r requirements.txt`
- Start command: `python app.py`
- Add `GROQ_API_KEY` under Environment Variables
