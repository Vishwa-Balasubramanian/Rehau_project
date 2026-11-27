"""Terminal chat with the project's hosted models. Run: python chat_llms.py."""

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, APITimeoutError, AzureOpenAI, OpenAI


def ask(client, deployment, history, question):
    """Keep only successful exchanges in this model's conversation."""
    messages = history + [{"role": "user", "content": question}]
    options = {"max_completion_tokens": 2048} if deployment == "gpt-6-luna" else {}
    response = client.chat.completions.create(
        model=deployment, messages=messages, **options
    )
    if not response.choices or not response.choices[0].message.content:
        return "No text returned. Please try again."
    answer = response.choices[0].message.content
    history.extend([
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ])
    if response.choices[0].finish_reason == "length":
        return answer + "\n[Response limit reached. Ask me to continue.]"
    return answer


def main():
    load_dotenv(Path(__file__).with_name(".env"))
    key = os.environ.get("LLM_API_KEY", "").strip()
    if not key:
        raise SystemExit("Set LLM_API_KEY in the project's .env file first.")

    print("Choose a model: 1 = GPT, 2 = DeepSeek, 3 = Both")
    while True:
        choice = input("Model [3]: ").strip() or "3"
        if choice in {"1", "2", "3"}:
            break
        print("Please enter 1, 2, or 3.")

    models = []
    if choice in {"1", "3"}:
        models.append(("GPT", AzureOpenAI(
            api_version="2024-12-01-preview",
            azure_endpoint="https://foundry-dev-project-uni-bt.cognitiveservices.azure.com/",
            api_key=key, timeout=60.0, max_retries=0,
        ), "gpt-6-luna", []))
    if choice in {"2", "3"}:
        models.append(("DeepSeek", OpenAI(
            base_url="https://foundry-dev-project-uni-bt.services.ai.azure.com/openai/v1/",
            api_key=key, timeout=60.0, max_retries=0,
        ), "DeepSeek-V4.1-Flash", []))

    print("\nChat ready. Type /clear to reset the conversation or exit to quit.")
    print("History stays in memory for this session; each model has its own history.")
    try:
        while True:
            question = input("\nYou: ").strip()
            if not question:
                continue
            if question.lower() in {"exit", "quit", "/exit"}:
                break
            if question.lower() == "/clear":
                for _, _, _, history in models:
                    history.clear()
                print("Conversation cleared.")
                continue
            for label, client, deployment, history in models:
                print(f"\n{label} is thinking...", flush=True)
                try:
                    print(f"{label}: {ask(client, deployment, history, question)}")
                except APITimeoutError:
                    print(f"{label}: Request timed out. Please try again.")
                except APIConnectionError:
                    print(f"{label}: Cannot connect. Check your network or VPN.")
                except APIStatusError as error:
                    hints = {
                        401: "Check LLM_API_KEY in .env.",
                        403: "Check your access to this Azure resource.",
                        404: "Check the endpoint and deployment name.",
                        429: "Rate or quota limit reached. Try again later.",
                    }
                    print(f"{label}: HTTP {error.status_code}. " + hints.get(
                        error.status_code, "Request failed. Retry or use /clear if the conversation is too long."
                    ))
    finally:
        for _, client, _, _ in models:
            client.close()
    print("Goodbye!")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nChat closed.")
