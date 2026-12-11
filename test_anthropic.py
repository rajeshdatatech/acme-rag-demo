import os
from dotenv import load_dotenv
import anthropic

load_dotenv()

client = anthropic.Anthropic()

try:
    model = "claude-haiku-4-5"
    message = client.messages.create(
        model=model,
        max_tokens=200,
        messages=[{"role": "user", "content": "Say hello in one sentence."}]
    )
except Exception:
    model = "claude-sonnet-4-5"
    message = client.messages.create(
        model=model,
        max_tokens=200,
        messages=[{"role": "user", "content": "Say hello in one sentence."}]
    )

print(f"Model: {model}")
print(message.content[0].text)