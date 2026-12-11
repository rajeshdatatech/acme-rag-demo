import json

name = "Rajesh"
age = 35

def greet(person):
    return f"Hello, {person}!"

print(greet(name))
print(f"Age: {age}")

data = {"name": name, "age": age, "learning": "AI Solutions Engineer"}
print(json.dumps(data, indent=2))