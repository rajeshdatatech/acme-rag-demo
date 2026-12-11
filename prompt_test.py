import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

policy = "Employees get 12 sick days per year. Sick days do not carry over to next year."

bad = "Tell me about leave policy"
good = f"""You are an HR helpdesk assistant. Answer only from the policy text below. If it's not in the text, say "I don't know." Answer in 2-3 sentences.
Policy: {policy}
Question: How many vacation days do I get?"""

for label, prompt in [("BAD PROMPT", bad), ("GOOD PROMPT", good)]:
    print(f"\n--- {label} ---")
    r = client.models.generate_content(model="gemini-3.5-flash", contents=prompt)
    print(r.text)