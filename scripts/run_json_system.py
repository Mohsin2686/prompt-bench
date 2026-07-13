import requests
import json

def run_prompt_with_system(system, user_prompt, model="mistral", temperature=0.0):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": user_prompt,
            "system": system,
            "stream": False,
            "options": {"temperature": temperature}
        }
    )
    return response.json()

def is_valid_json_schema(text):
    text = text.strip()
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

system_instruction = 'Answer in strict JSON only, no other text: {"reasoning": "...", "answer": "..."}'

results = []

for i, q in enumerate(questions):
    print(f"Running JSON (system-prompt) question {i+1}/20...")
    user_prompt = f"Q: {q['question']}"

    r = run_prompt_with_system(system_instruction, user_prompt)
    text = r["response"]
    valid, parsed = is_valid_json_schema(text)

    results.append({
        "question": q["question"],
        "gold_answer": q["gold_answer"],
        "strategy": "json-system",
        "raw_response": text,
        "valid_schema": valid,
        "parsed": parsed
    })

with open("results_day6_json_system.json", "w") as f:
    json.dump(results, f, indent=2)

valid_count = sum(1 for r in results if r["valid_schema"])
print(f"\nValid JSON schema: {valid_count}/20")