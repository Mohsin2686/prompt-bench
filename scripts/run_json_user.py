import requests
import json
import time

def run_prompt(prompt, model="mistral", temperature=0.0):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature}
        }
    )
    return response.json()

def is_valid_json_schema(text):
    """Try to parse as JSON and check for required keys."""
    text = text.strip()
    # Models often wrap JSON in markdown fences or add extra text — try to isolate the {...}
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        return False, None
    candidate = text[start:end+1]
    try:
        obj = json.loads(candidate)
    except json.JSONDecodeError:
        return False, None
    if "reasoning" in obj and "answer" in obj:
        return True, obj
    return False, obj

with open("benchmark_20.json") as f:
    questions = json.load(f)

template = '''Answer in strict JSON only, no other text: {{"reasoning": "...", "answer": "..."}}
Q: {question}'''

results = []

for i, q in enumerate(questions):
    print(f"Running JSON (user-message) question {i+1}/20...")
    prompt = template.format(question=q["question"])

    r = run_prompt(prompt)
    text = r["response"]
    valid, parsed = is_valid_json_schema(text)

    results.append({
        "question": q["question"],
        "gold_answer": q["gold_answer"],
        "strategy": "json-user",
        "raw_response": text,
        "valid_schema": valid,
        "parsed": parsed
    })

with open("results_day6_json_user.json", "w") as f:
    json.dump(results, f, indent=2)

valid_count = sum(1 for r in results if r["valid_schema"])
print(f"\nValid JSON schema: {valid_count}/20")