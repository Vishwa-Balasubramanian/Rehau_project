# REHAU Hosted-Model Comparison Chat

A terminal application for comparing two models hosted in Microsoft Azure AI Foundry. A user can chat with GPT, DeepSeek or both models side by side while each model maintains its own in-memory conversation history.

## Problem and approach

The project provides a lightweight way to compare model answers through the same prompt sequence without building a web interface or storing conversations.

```mermaid
flowchart LR
    A[Terminal question] --> B{Selected mode}
    B --> C[Azure OpenAI GPT deployment]
    B --> D[Azure AI DeepSeek endpoint]
    C --> E[Independent GPT history]
    D --> F[Independent DeepSeek history]
    E --> G[Side-by-side terminal output]
    F --> G
```

## Features

- choose GPT, DeepSeek or both at startup;
- keep successful exchanges in separate per-model histories;
- reset both conversations with `/clear`;
- exit with `exit`, `quit` or `/exit`;
- report actionable messages for authentication, access, endpoint, timeout and quota errors; and
- close API clients cleanly when the session ends.

## Requirements

- Python 3.10 or newer
- access to the Azure resources and deployments configured in `chat_llms.py`
- a compatible API key

Install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Create a local `.env` file:

```env
LLM_API_KEY=your_azure_ai_foundry_key
```

The `.env` file is ignored by Git and must never be committed.

## Run

```bash
python chat_llms.py
```

Choose `1` for GPT, `2` for DeepSeek or `3` for both. When both are selected, the same question is sent sequentially to each model and the responses are printed with model labels.

For a one-request connectivity check:

```bash
python test_both_llms.py
```

## Limitations

- Endpoint URLs, API versions and deployment names are currently hardcoded.
- The application has no automated tests, structured evaluation or latency/cost reporting.
- Conversations exist only in memory and disappear when the process exits.
- Both models currently share one environment variable for authentication.
- Requests are sequential, so side-by-side mode waits for one model before calling the other.

Future work could move endpoint configuration into environment variables, execute comparisons concurrently and record response quality, latency and token usage in a reproducible evaluation file.
