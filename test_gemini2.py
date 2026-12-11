import os
from google import genai
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Say 'Day 1 done' in one sentence."
)
print(response.text)
