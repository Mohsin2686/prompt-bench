from openai import OpenAI
import json
import os

client = OpenAI()  # reads OPENAI_API_KEY from environment automatically

def run_openai_json(question, model="gpt-4o-mini"):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": 'Answer in strict JSON only: {"reasoning": "...", "answer": "..."}. The "answer" field must be a single number or short string, never a nested object.'},
            {"role": "user", "content": f"Q: {question}"}
        ],
        response_format={"type": "json_object"}
    )
    return response.choices[0].message.content

def is_valid_json_schema(text):
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        return False, None
    if "reasoning" in obj and "answer" in obj:
        return True, obj
    return False, obj

with open("benchmark_20.json") as f:
    questions = json.load(f)

results = []

for i, q in enumerate(questions):
    print(f"Running OpenAI JSON question {i+1}/20...")
    text = run_openai_json(q["question"])
    valid, parsed = is_valid_json_schema(text)

    results.append({
        "question": q["question"],
        "gold_answer": q["gold_answer"],
        "strategy": "json-openai-forced",
        "raw_response": text,
        "valid_schema": valid,
        "parsed": parsed
    })

with open("results_day6_json_openai.json", "w") as f:
    json.dump(results, f, indent=2)

valid_count = sum(1 for r in results if r["valid_schema"])
print(f"\nValid JSON schema: {valid_count}/20")