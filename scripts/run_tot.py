puzzle_questions = [
    "A farmer has a fox, a chicken, and a bag of grain. He needs to cross a river with a boat that only holds him and one item at a time. If left alone, the fox eats the chicken, and the chicken eats the grain. How does he get everything across safely?",
    "You have two ropes, each of which takes exactly 60 minutes to burn, but they don't burn at a consistent rate. How do you measure exactly 45 minutes using these two ropes and a lighter?"
]

import requests
import time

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

gen_prompt_template = """Question: {q}
Generate 3 different approaches to solve this, labeled A/B/C. For each, briefly describe the strategy in 2-3 sentences — don't fully solve it yet, just outline the approach."""

eval_prompt_template = """Here are 3 candidate approaches to this question:

Question: {q}

{candidates}

Which approach (A, B, or C) is most likely to lead to a correct solution, and why? Then use that approach to actually solve the problem and give a final answer."""

def run_tot(question, model="mistral"):
    total_tokens = 0

    # Step 1: generate 3 candidate approaches
    gen_prompt = gen_prompt_template.format(q=question)
    start = time.time()
    gen_result = run_prompt(gen_prompt, model=model, temperature=0.7)
    gen_time = time.time() - start
    candidates_text = gen_result["response"]
    total_tokens += gen_result.get("eval_count", 0)

    print("=== CANDIDATES ===")
    print(candidates_text)

    # Step 2: evaluate and pick the best, then solve
    eval_prompt = eval_prompt_template.format(q=question, candidates=candidates_text)
    start = time.time()
    eval_result = run_prompt(eval_prompt, model=model, temperature=0.0)
    eval_time = time.time() - start
    final_text = eval_result["response"]
    total_tokens += eval_result.get("eval_count", 0)

    print("\n=== EVALUATION + FINAL ANSWER ===")
    print(final_text)

    return {
        "question": question,
        "candidates": candidates_text,
        "final_response": final_text,
        "total_tokens": total_tokens,
        "total_latency": round(gen_time + eval_time, 2)
    }

if __name__ == "__main__":
    results = []
    for q in puzzle_questions:
        print(f"\n\n##### QUESTION: {q[:60]}... #####")
        r = run_tot(q)
        results.append(r)

    import json
    with open("results_day10_tot.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\n\nDone. Saved to results_day10_tot.json")