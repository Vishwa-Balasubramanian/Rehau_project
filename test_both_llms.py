import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, AzureOpenAI

load_dotenv(Path(__file__).with_name(".env"))
key = os.environ.get("LLM_API_KEY")
if not key or not key.strip():
    raise SystemExit("API key not found. Set LLM_API_KEY in the project's .env file.")

q = [{"role": "user", "content": "What is the capital of France?"}]

# DeepSeek-V4.1-Flash
ds = OpenAI(
    base_url="https://foundry-dev-project-uni-bt.services.ai.azure.com/openai/v1/",
    api_key=key,
)
r = ds.chat.completions.create(model="DeepSeek-V4.1-Flash", messages=q)
print("DeepSeek:", r.choices[0].message.content)

# gpt-6-luna
gpt = AzureOpenAI(
    api_version="2024-12-01-preview",
    azure_endpoint="https://foundry-dev-project-uni-bt.cognitiveservices.azure.com/",
    api_key=key,
)
r = gpt.chat.completions.create(
    model="gpt-6-luna", messages=q, max_completion_tokens=200
)
print("GPT:", r.choices[0].message.content)

    