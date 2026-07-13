import json
import re

with open("results_day3.json") as f:
    results = json.load(f)

def score(results, strategy):
    subset = [r for r in results if r["strategy"] == strategy]
    correct = sum(1 for r in subset if r["extracted"] == r["gold_answer"])
    return correct, len(subset)

def extract_answer(text):
    text = text.replace(",", "")
    nums = re.findall(r'-?\d+\.?\d*', text)
    if not nums:
        return None
    return nums[-1].rstrip(".")

for r in results:
    r["extracted"] = extract_answer(r["response"])

zs_correct, zs_total = score(results, "zero-shot")
fs_correct, fs_total = score(results, "few-shot")
print(f"Zero-shot: {zs_correct}/{zs_total}")
print(f"Few-shot: {fs_correct}/{fs_total}")