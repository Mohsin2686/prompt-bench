from datasets import load_dataset
import json

ds = load_dataset("openai/gsm8k", "main", split="test")

def get_gold_answer(answer_text):
    return answer_text.split("####")[-1].strip().replace(",", "").replace("$", "")

subset = ds.select(range(20))  # first 20 questions

questions = []
for ex in subset:
    questions.append({
        "question": ex["question"],
        "gold_answer": get_gold_answer(ex["answer"])
    })

with open("benchmark_20.json", "w") as f:
    json.dump(questions, f, indent=2)

print(f"Saved {len(questions)} questions to benchmark_20.json")
for q in questions[:3]:
    print(q)