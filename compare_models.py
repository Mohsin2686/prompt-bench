import json

def compute_stats(results, strategy):
    subset = [r for r in results if r["strategy"] == strategy]
    correct = sum(1 for r in subset if r["extracted"] == r["gold_answer"])
    accuracy = correct / len(subset) if subset else 0
    return correct, len(subset), accuracy

with open("results_day13_openai.json") as f:
    openai_results = json.load(f)

strategies = ["zero-shot", "few-shot", "cot", "self-consistency"]

print(f"{'Strategy':<20}{'Mistral (local)':<20}{'GPT-4o-mini':<20}")
mistral_scores = {
    "zero-shot": "8/20 (40%)",
    "few-shot": "7/20 (35%)",
    "cot": "8/20 (40%)",
    "self-consistency": "9/20 (45%)"
}

for strategy in strategies:
    correct, total, acc = compute_stats(openai_results, strategy)
    print(f"{strategy:<20}{mistral_scores[strategy]:<20}{f'{correct}/{total} ({acc*100:.0f}%)':<20}")