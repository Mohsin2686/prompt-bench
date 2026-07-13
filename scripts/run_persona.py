import requests
import re

def run_with_system(system, user_prompt, model="mistral", temperature=0.0):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": user_prompt,
            "system": system,
            "stream": False,
            "options": {"temperature": temperature}
        }
    )
    return response.json()["response"]

def extract_answer(text):
    text = text.replace(",", "")
    nums = re.findall(r'-?\d+\.?\d*', text)
    return nums[-1].rstrip(".") if nums else None

question = "Kylar went to the store to buy glasses for his new apartment. One glass costs $5, but every second glass costs only 60% of the price. Kylar wants to buy 16 glasses. How much does he need to pay for them?"
gold_answer = "64"

personas = {
    "terse_senior_engineer": "You are a terse senior engineer. Answer concisely, no fluff, just the logic and the number.",
    "patient_teacher": "You are a patient teacher explaining math to a curious student. Be warm, thorough, and explain each step clearly.",
    "skeptical_reviewer": "You are a skeptical reviewer double-checking someone else's math. Look for errors, question assumptions, and verify each step before concluding."
}

results = {}

for name, system_prompt in personas.items():
    print(f"\n=== {name} ===")
    response = run_with_system(system_prompt, f"Q: {question}\nA:")
    extracted = extract_answer(response)
    correct = extracted == gold_answer
    results[name] = {
        "response": response,
        "extracted": extracted,
        "correct": correct
    }
    print(response)
    print(f"\nExtracted: {extracted} | Correct: {correct}")

import json
with open("results_day11_personas.json", "w") as f:
    json.dump(results, f, indent=2)