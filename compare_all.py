import json
import re

def extract_answer(text):
    text = text.replace(",", "")
    nums = re.findall(r'-?\d+\.?\d*', text)
    if not nums:
        return None
    return nums[-1].rstrip(".")

with open("results_day3.json") as f:
    day3 = json.load(f)

with open("results_day4_cot.json") as f:
    day4 = json.load(f)

with open("results_day5_selfconsistency.json") as f:
    day5 = json.load(f)



all_results = day3 + day4 + day5

def compute_stats(results, strategy):
    subset = [r for r in results if r["strategy"] == strategy]
    correct = sum(1 for r in subset if r["extracted"] == r["gold_answer"])
    accuracy = correct / len(subset) if subset else 0

    # tokens/latency only exist for CoT results (Day 3 script didn't log them)
    latencies = [r["latency_sec"] for r in subset if "latency_sec" in r]
    tokens = [r["tokens"] for r in subset if r.get("tokens") is not None]

    avg_latency = sum(latencies) / len(latencies) if latencies else None
    avg_tokens = sum(tokens) / len(tokens) if tokens else None

    return {
        "strategy": strategy,
        "accuracy": f"{correct}/{len(subset)} ({accuracy*100:.0f}%)",
        "avg_latency_sec": round(avg_latency, 2) if avg_latency else "n/a",
        "avg_tokens": round(avg_tokens, 1) if avg_tokens else "n/a"
    }

table = [
    compute_stats(all_results, "zero-shot"),
    compute_stats(all_results, "few-shot"),
    compute_stats(all_results, "cot"),
]

table.append(compute_stats(all_results, "self-consistency"))

print(f"{'Strategy':<12}{'Accuracy':<15}{'Avg Latency (s)':<18}{'Avg Tokens':<12}")
for row in table:
    print(f"{row['strategy']:<12}{row['accuracy']:<15}{str(row['avg_latency_sec']):<18}{str(row['avg_tokens']):<12}")

cot_stats = compute_stats(all_results, "cot")
sc_stats = compute_stats(all_results, "self-consistency")

cot_acc = int(cot_stats["accuracy"].split("/")[0])
sc_acc = int(sc_stats["accuracy"].split("/")[0])
acc_gain = sc_acc - cot_acc

print(f"\nSelf-consistency vs single CoT: +{acc_gain} correct answers (out of 20)")
print(f"Token cost: ~{sc_stats['avg_tokens']} vs {cot_stats['avg_tokens']} avg tokens/question (~5x)")