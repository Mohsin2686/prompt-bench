import requests
import re
import json
import time

def run_prompt(prompt, model="mistral"):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": model, "prompt": prompt, "stream": False}
    )
    return response.json()

def extract_answer(text):
    text = text.replace(",", "")
    nums = re.findall(r'-?\d+\.?\d*', text)
    if not nums:
        return None
    return nums[-1].rstrip(".")

with open("benchmark_20.json") as f:
    questions = json.load(f)

cot = "Q: {question}\nA: Let's think step by step."

results = []

for i, q in enumerate(questions):
    print(f"Running CoT question {i+1}/20...")

    prompt = cot.format(question=q["question"])

    start = time.time()
    raw = run_prompt(prompt)
    latency = time.time() - start

    response_text = raw["response"]
    extracted = extract_answer(response_text)

    # Ollama returns token counts if available
    tokens = raw.get("eval_count", None)

    results.append({
        "question": q["question"],
        "gold_answer": q["gold_answer"],
        "strategy": "cot",
        "response": response_text,
        "extracted": extracted,
        "latency_sec": round(latency, 2),
        "tokens": tokens
    })

with open("results_day4_cot.json", "w") as f:
    json.dump(results, f, indent=2)

print("Done. Saved to results_day4_cot.json")