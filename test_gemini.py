import os
import google.generativeai as genai
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-2.5-flash")
print(model.generate_content("Say 'Day 1 done' in one sentence.").text)
