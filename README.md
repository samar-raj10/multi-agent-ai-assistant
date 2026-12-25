# Multi-Agent AI Research Assistant

A web research application that turns a question into a structured report. A
Streamlit interface sends requests to a FastAPI service, where a LangGraph
workflow runs a researcher, analyst, and writer in sequence. Web results come
from DuckDuckGo Search; Groq-powered language models summarize, analyze, and
write the report.

## Features

- Research a topic from the web and return source titles, URLs, and snippets.
- Run the findings through separate analysis and report-writing steps.
- View the report, findings, analysis, and sources in the Streamlit UI.
- Download the final report as Markdown.
- Inspect workflow traces with optional LangSmith tracing.
- Use the backend directly through its FastAPI endpoints and interactive API
  docs.

## Getting started

### Prerequisites

- Python 3.10 or newer.
- A [Groq API key](https://console.groq.com/keys).
- Internet access for web search and model requests.

### Install

Clone the repository and enter the project directory:

```bash
git clone https://github.com/samar-raj10/multi-agent-ai-assistant.git
cd multi-agent-ai-assistant
```

Create and activate a virtual environment, then install the pinned
dependencies:

```bash
python -m venv .venv
```

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS or Linux
source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
```

### Configure

Create a `.env` file in the project root:

```dotenv
GROQ_API_KEY=your_groq_api_key
# Optional; defaults to openai/gpt-oss-20b
GROQ_MODEL=openai/gpt-oss-20b
```

Keep API keys private and do not commit the `.env` file. The web search tool
uses DuckDuckGo Search and does not require a separate search API key.

LangSmith tracing is optional. To enable it, add your LangSmith credentials and
project to `.env`:

```dotenv
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key
LANGCHAIN_PROJECT=ai-research-assistant
```

`LANGSMITH_PROJECT` can also be set to change the project name displayed in the
UI.

### Run the app

Start the API from the project root in one terminal:

```bash
uvicorn api:app --reload
```

In a second terminal, with the same virtual environment activated, start the
Streamlit UI:

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit (usually
`http://localhost:8501`), enter a research question, and select **Research
Topic**. The backend listens at `http://127.0.0.1:8000` by default; set
`API_BASE_URL` in `.env` if it is running elsewhere.

### Use the API directly

FastAPI's interactive documentation is available at
[`http://127.0.0.1:8000/docs`](http://127.0.0.1:8000/docs). Check the service
health:

```bash
curl http://127.0.0.1:8000/health
```

Submit a research question (use `curl.exe` instead of `curl` in Windows
PowerShell):

```bash
curl -X POST http://127.0.0.1:8000/research -H "Content-Type: application/json" -d '{"query":"How are AI agents used in software development?"}'
```

The response contains `query`, `findings`, `analysis`, `report`, and `sources`.
Queries must be between 3 and 500 characters.

## Project layout

| Path | Purpose |
| --- | --- |
| `app.py` | Streamlit user interface |
| `api.py` | FastAPI application and `/health` and `/research` endpoints |
| `workflow.py` | LangGraph workflow connecting the agents |
| `agents/researcher.py` | Web search and research findings |
| `agents/analyst.py` | Findings analysis |
| `agents/writer.py` | Structured Markdown report generation |
| `tools/web_search.py` | DuckDuckGo Search integration |
| `tests/` | API, workflow, agent, search, and report tests |

## Run tests

With the virtual environment activated and dependencies installed:

```bash
python -m pytest
```

## Help and documentation

- Open an [issue](https://github.com/samar-raj10/multi-agent-ai-assistant/issues)
  for questions, bug reports, or feature requests.
- Browse the [interactive API docs](http://127.0.0.1:8000/docs) while the
  backend is running.
- See the [Groq documentation](https://console.groq.com/docs) for model API
  information and the [LangSmith documentation](https://docs.smith.langchain.com/)
  for tracing.

## Contributing and maintenance

The project is maintained in
[samar-raj10/multi-agent-ai-assistant](https://github.com/samar-raj10/multi-agent-ai-assistant).
No individual maintainer or separate contribution guide is currently listed.
To contribute, open an issue to discuss a change or submit a pull request.
Please keep changes focused and run `python -m pytest` before submitting.

## License

No `LICENSE` file is currently present in the repository. Check with the
maintainers before redistributing or reusing the project.
