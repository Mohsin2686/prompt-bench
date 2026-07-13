import requests
import json

def run_prompt(prompt, model="mistral"):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": model, "prompt": prompt, "stream": False}
    )
    return response.json()["response"]

import re

# def extract_answer(text):
#     nums = re.findall(r'-?\d+\.?\d*', text)
#     return nums[-1] if nums else None

def extract_answer(text):
    # Remove commas from numbers like "57,500" -> "57500"
    text = text.replace(",", "")
    nums = re.findall(r'-?\d+\.?\d*', text)
    if not nums:
        return None
    ans = nums[-1]
    # Strip trailing period (e.g. "18." -> "18")
    ans = ans.rstrip(".")
    return ans

with open("benchmark_20.json") as f:
    questions = json.load(f)

zero_shot = "Q: {question}\nA:"
few_shot = """Q: If a train travels 60 mph for 2 hours, how far?
A: 60 * 2 = 120 miles.

Q: A shirt costs $20, discounted 25%. New price?
A: 20 * 0.75 = $15.

Q: A shopkeeper had 40 apples and sold 15, then bought 10 more. How many apples now?
A: 40 - 15 + 10 = 35 apples.

Q: {question}
A:"""

results = []

for i, q in enumerate(questions):
    print(f"Running question {i+1}/20...")

    zs_prompt = zero_shot.format(question=q["question"])
    fs_prompt = few_shot.format(question=q["question"])

    zs_response = run_prompt(zs_prompt)
    fs_response = run_prompt(fs_prompt)

    results.append({
        "question": q["question"],
        "gold_answer": q["gold_answer"],
        "strategy": "zero-shot",
        "response": zs_response,
        "extracted": extract_answer(zs_response)
    })

    results.append({
        "question": q["question"],
        "gold_answer": q["gold_answer"],
        "strategy": "few-shot",
        "response": fs_response,
        "extracted": extract_answer(fs_response)
    })

with open("results_day3.json", "w") as f:
    json.dump(results, f, indent=2)

print("Done. Saved to results_day3.json")


def score(results, strategy):
    subset = [r for r in results if r["strategy"] == strategy]
    correct = sum(1 for r in subset if r["extracted"] == r["gold_answer"])
    return correct, len(subset)

zs_correct, zs_total = score(results, "zero-shot")
fs_correct, fs_total = score(results, "few-shot")

print(f"Zero-shot: {zs_correct}/{zs_total}")
print(f"Few-shot: {fs_correct}/{fs_total}")

