import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

LEAVE = {
    "E101": {"employee_id": "E101", "sick_days_left": 8, "vacation_days_left": 12},
    "E102": {"employee_id": "E102", "sick_days_left": 3, "vacation_days_left": 5},
}

def get_leave_balance(employee_id):
    return LEAVE.get(employee_id, {"employee_id": employee_id, "error": "not found"})

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_leave_balance",
            "description": "Look up an employee's real sick and vacation days left.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {"type": "string", "description": "Employee ID, e.g. E101"},
                },
                "required": ["employee_id"],
            },
        },
    }
]

messages = [
    {"role": "user", "content": "How many sick days does E101 have left? Reply with JSON only, like {\"employee_id\": \"E101\", \"sick_days_left\": 8}."}
]

response = client.chat.completions.create(
    model="gpt-4o-mini", messages=messages, tools=tools, tool_choice="auto",
)
msg = response.choices[0].message
print("MODEL REPLY:", msg.content)
print("TOOL CALLS:", msg.tool_calls)

if msg.tool_calls:
    for call in msg.tool_calls:
        args = json.loads(call.function.arguments)
        print("CALLING:", call.function.name, args)
        result = get_leave_balance(**args)
        print("REAL RESULT:", result)
        messages.append(msg)
        messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})

    final = client.chat.completions.create(model="gpt-4o-mini", messages=messages, tools=tools)
    print("FINAL JSON:", final.choices[0].message.content)
    print("PARSED:", json.loads(final.choices[0].message.content))
else:
    print("No tool call — the model answered from memory. That is the bug tool calling fixes.")