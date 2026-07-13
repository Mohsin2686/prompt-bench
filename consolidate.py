import json

def load(path):
    with open(path) as f:
        return json.load(f)

all_records = []

# Day 3 — zero-shot & few-shot
for r in load("results_day3.json"):
    all_records.append({
        "strategy": r["strategy"],
        "correct": r["extracted"] == r["gold_answer"],
        "latency_s": r.get("latency_sec"),
        "tokens": r.get("tokens"),
    })

# Day 4 — CoT
for r in load("results_day4_cot.json"):
    all_records.append({
        "strategy": r["strategy"],
        "correct": r["extracted"] == r["gold_answer"],
        "latency_s": r.get("latency_sec"),
        "tokens": r.get("tokens"),
    })

# Day 5 — self-consistency
for r in load("results_day5_selfconsistency.json"):
    all_records.append({
        "strategy": r["strategy"],
        "correct": r["extracted"] == r["gold_answer"],
        "latency_s": r.get("latency_sec"),
        "tokens": r.get("tokens"),
    })

# Day 6 — JSON output (accuracy not the focus here, but include schema compliance)
for path, strategy_name in [
    ("results_day6_json_user.json", "json-user"),
    ("results_day6_json_system.json", "json-system"),
    ("results_day6_json_openai.json", "json-openai"),
]:
    for r in load(path):
        all_records.append({
            "strategy": strategy_name,
            "correct": r.get("valid_schema"),  # different metric: schema validity, not math correctness
            "latency_s": None,
            "tokens": None,
        })

with open("results.jsonl", "w") as f:
    for rec in all_records:
        f.write(json.dumps(rec) + "\n")

print(f"Wrote {len(all_records)} records to results.jsonl")