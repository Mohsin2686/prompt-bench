import requests
import re
import json
import time
from collections import Counter

def run_prompt(prompt, model="mistral", temperature=0.7):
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

def extract_answer(text):
    text = text.replace(",", "")
    nums = re.findall(r'-?\d+\.?\d*', text)
    if not nums:
        return None
    return nums[-1].rstrip(".")

cot = "Q: {question}\nA: Let's think step by step."

def self_consistency(question, n=5):
    answers = []
    total_tokens = 0
    for _ in range(n):
        r = run_prompt(cot.format(question=question), temperature=0.7)
        ans = extract_answer(r["response"])
        answers.append(ans)
        total_tokens += r.get("eval_count", 0)

    vote_counts = Counter(answers)
    winner = vote_counts.most_common(1)[0][0]
    return winner, vote_counts, total_tokens

with open("benchmark_20.json") as f:
    questions = json.load(f)

results = []

for i, q in enumerate(questions):
    print(f"Running self-consistency question {i+1}/20...")

    start = time.time()
    winner, vote_counts, total_tokens = self_consistency(q["question"], n=5)
    latency = time.time() - start

    results.append({
        "question": q["question"],
        "gold_answer": q["gold_answer"],
        "strategy": "self-consistency",
        "extracted": winner,
        "vote_counts": dict(vote_counts),
        "latency_sec": round(latency, 2),
        "tokens": total_tokens
    })

with open("results_day5_selfconsistency.json", "w") as f:
    json.dump(results, f, indent=2)

print("Done. Saved to results_day5_selfconsistency.json")