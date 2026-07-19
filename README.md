---
title: Multi Agent Research Assistant
emoji: 🔍
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 4.44.0
app_file: app.py
pinned: false
---

# Multi-Agent Research & Report Assistant

A small pipeline of three cooperating AI agents:

1. **Researcher** — generates search queries and pulls results from the web
2. **Summarizer** — condenses raw findings into structured notes
3. **Writer** — turns those notes into a polished, formatted report

Built with Hugging Face Inference API (`Qwen/Qwen2.5-72B-Instruct`) and free
DuckDuckGo search via `ddgs`. No paid API keys required.
