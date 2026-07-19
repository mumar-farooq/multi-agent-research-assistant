import os
import gradio as gr
from groq import Groq
from ddgs import DDGS

# ---------------------------------------------------------------------------
# LLM setup — Groq (free tier, very fast, hosts open models like Llama)
# ---------------------------------------------------------------------------
# Needs GROQ_API_KEY set as an environment variable (Render: Environment tab).
# Get a free key at https://console.groq.com/keys
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

MODEL = "llama-3.3-70b-versatile"  # check console.groq.com/docs/models for current options


def call_llm(system_prompt: str, user_prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=1024,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Agent 1: Researcher — generates queries, searches the web
# ---------------------------------------------------------------------------
def researcher_agent(topic: str, num_queries: int = 3, results_per_query: int = 3):
    query_prompt = (
        f"Generate {num_queries} concise, distinct web search queries to research "
        f"the topic: '{topic}'. Return only a numbered list, nothing else."
    )
    queries_text = call_llm("You generate focused web search queries.", query_prompt)
    queries = [
        q.split(".", 1)[-1].strip()
        for q in queries_text.split("\n")
        if q.strip()
    ][:num_queries]

    sources = []
    try:
        with DDGS() as ddgs:
            for q in queries:
                for r in ddgs.text(q, max_results=results_per_query):
                    sources.append(
                        {
                            "query": q,
                            "title": r.get("title", "Untitled"),
                            "url": r.get("href", ""),
                            "snippet": r.get("body", ""),
                        }
                    )
    except Exception as e:
        sources.append({"query": "error", "title": "Search failed", "url": "", "snippet": str(e)})

    return sources


# ---------------------------------------------------------------------------
# Agent 2: Summarizer — condenses raw sources into structured notes
# ---------------------------------------------------------------------------
def summarizer_agent(sources: list) -> str:
    if not sources:
        return "No sources found."
    combined = "\n\n".join(
        f"Source: {s['title']}\nURL: {s['url']}\nSnippet: {s['snippet']}"
        for s in sources
    )
    prompt = (
        "Summarize the key facts and insights from these sources as grouped, "
        f"concise bullet points:\n\n{combined}"
    )
    return call_llm("You are a precise, factual research summarizer.", prompt)


# ---------------------------------------------------------------------------
# Agent 3: Writer — turns notes into a polished report
# ---------------------------------------------------------------------------
def writer_agent(topic: str, summary: str) -> str:
    prompt = (
        f"Write a well-structured report on '{topic}' using these research notes:\n\n"
        f"{summary}\n\n"
        "Include: a short introduction, 3-5 sections with clear headers, and a "
        "conclusion. Use markdown formatting throughout."
    )
    return call_llm("You are a professional, clear report writer.", prompt)


# ---------------------------------------------------------------------------
# Pipeline orchestration
# ---------------------------------------------------------------------------
def run_pipeline(topic: str, progress=gr.Progress()):
    if not topic or not topic.strip():
        gr.Warning("Please enter a topic first.")
        return "", "", "", gr.update(visible=False)

    progress(0.08, desc="🔎 Researcher agent is searching the web...")
    sources = researcher_agent(topic)

    progress(0.5, desc="🧩 Summarizer agent is condensing findings...")
    summary = summarizer_agent(sources)

    progress(0.8, desc="✍️ Writer agent is drafting the report...")
    report = writer_agent(topic, summary)

    progress(1.0, desc="Done")

    sources_md = "\n".join(
        f"- [{s['title']}]({s['url']})" if s["url"] else f"- {s['title']}"
        for s in sources
    ) or "No sources found."

    return report, summary, sources_md, gr.update(visible=True)


# ---------------------------------------------------------------------------
# Theme & styling
# ---------------------------------------------------------------------------
theme = gr.themes.Soft(
    primary_hue="violet",
    secondary_hue="blue",
    neutral_hue="slate",
    font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui", "sans-serif"],
).set(
    body_background_fill="*neutral_950",
    body_background_fill_dark="*neutral_950",
    block_background_fill="*neutral_900",
    block_background_fill_dark="*neutral_900",
    block_border_width="1px",
    block_border_color="*neutral_800",
    block_radius="16px",
    button_primary_background_fill="linear-gradient(90deg, #7C3AED 0%, #3B82F6 100%)",
    button_primary_background_fill_hover="linear-gradient(90deg, #6D28D9 0%, #2563EB 100%)",
    button_primary_text_color="white",
    input_background_fill="*neutral_800",
    input_border_color="*neutral_700",
)

custom_css = """
#header {
    text-align: center;
    padding: 32px 16px 8px 16px;
}
#header h1 {
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(90deg, #A78BFA, #60A5FA);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 4px;
}
#header p {
    color: #94A3B8;
    font-size: 1.05rem;
    max-width: 640px;
    margin: 0 auto;
}
.agent-pill {
    display: inline-block;
    padding: 4px 14px;
    margin: 0 4px;
    border-radius: 999px;
    font-size: 0.85rem;
    font-weight: 600;
    background: rgba(124, 58, 237, 0.15);
    color: #C4B5FD;
    border: 1px solid rgba(124, 58, 237, 0.3);
}
#run-btn {
    height: 48px;
    font-size: 1.05rem;
    font-weight: 600;
    border-radius: 12px !important;
}
#report-box {
    border-radius: 16px;
    padding: 20px;
}
footer {visibility: hidden}
"""

# ---------------------------------------------------------------------------
# Gradio UI
# ---------------------------------------------------------------------------
with gr.Blocks(theme=theme, css=custom_css, title="Multi-Agent Research Assistant") as demo:

    with gr.Column(elem_id="header"):
        gr.Markdown("# 🔍 Multi-Agent Research Assistant")
        gr.Markdown(
            "Enter any topic and watch three AI agents collaborate to research and write a full report."
        )
        gr.HTML(
            """
            <div style="margin-top:14px;">
                <span class="agent-pill">🔎 Researcher</span>
                <span style="color:#475569;">→</span>
                <span class="agent-pill">🧩 Summarizer</span>
                <span style="color:#475569;">→</span>
                <span class="agent-pill">✍️ Writer</span>
            </div>
            """
        )

    with gr.Row():
        with gr.Column(scale=1, min_width=0):
            with gr.Group():
                topic_input = gr.Textbox(
                    label="Research Topic",
                    placeholder="e.g. The impact of AI agents on software engineering jobs",
                    lines=2,
                )
                run_btn = gr.Button("✨ Generate Report", elem_id="run-btn", variant="primary")
                gr.Examples(
                    examples=[
                        "The rise of AI agents in software engineering",
                        "How small businesses are using generative AI",
                        "The future of remote work in 2026",
                    ],
                    inputs=topic_input,
                    label="Try an example",
                )

    with gr.Column(visible=False) as results_col:
        gr.Markdown("### 📄 Final Report")
        report_output = gr.Markdown(elem_id="report-box")

        with gr.Accordion("🔧 See what each agent did", open=False):
            gr.Markdown("**Summarizer agent notes:**")
            summary_output = gr.Markdown()
            gr.Markdown("**Researcher agent sources:**")
            sources_output = gr.Markdown()

    run_btn.click(
        run_pipeline,
        inputs=topic_input,
        outputs=[report_output, summary_output, sources_output, results_col],
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)
