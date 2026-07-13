from openai import OpenAI
import json
import re
import time
from collections import Counter

client = OpenAI()

def run_openai_prompt(prompt, model="gpt-4o-mini", temperature=0.0):
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature
    )
    text = response.choices[0].message.content
    tokens = response.usage.completion_tokens
    return text, tokens

def extract_answer(text):
    text = text.replace(",", "")
    nums = re.findall(r'-?\d+\.?\d*', text)
    return nums[-1].rstrip(".") if nums else None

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
cot = "Q: {question}\nA: Let's think step by step."

results = []

def run_strategy(strategy_name, template, question, gold, n=1, temperature=0.0):
    all_answers = []
    total_tokens = 0
    start = time.time()
    for _ in range(n):
        prompt = template.format(question=question)
        text, tokens = run_openai_prompt(prompt, temperature=temperature)
        ans = extract_answer(text)
        all_answers.append(ans)
        total_tokens += tokens
    latency = time.time() - start

    if n == 1:
        final_answer = all_answers[0]
    else:
        final_answer = Counter(all_answers).most_common(1)[0][0]

    return {
        "question": question,
        "gold_answer": gold,
        "strategy": strategy_name,
        "extracted": final_answer,
        "tokens": total_tokens,
        "latency_sec": round(latency, 2)
    }

for i, q in enumerate(questions):
    print(f"Question {i+1}/20...")

    results.append(run_strategy("zero-shot", zero_shot, q["question"], q["gold_answer"]))
    results.append(run_strategy("few-shot", few_shot, q["question"], q["gold_answer"]))
    results.append(run_strategy("cot", cot, q["question"], q["gold_answer"]))
    results.append(run_strategy("self-consistency", cot, q["question"], q["gold_answer"], n=5, temperature=0.7))

with open("results_day13_openai.json", "w") as f:
    json.dump(results, f, indent=2)

print("Done. Saved to results_day13_openai.json")