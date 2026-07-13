import requests
import json

def run_prompt(prompt, model="mistral", temperature=0.0):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature}
        }
    )
    return response.json()["response"]

def is_valid_json(text):
    text = text.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        return False
    try:
        json.loads(text[start:end+1])
        return True
    except json.JSONDecodeError:
        return False

question = "A robe takes 2 bolts of blue fiber and half that much white fiber. How many bolts in total does it take?"

plain_prompt = f'''Answer in strict JSON only, no other text: {{"reasoning": "...", "answer": "..."}}
Q: {question}'''

# Prefill trick: end the prompt with the opening brace ourselves
prefill_prompt = f'''Answer in strict JSON only: {{"reasoning": "...", "answer": "..."}}
Q: {question}
A: {{'''

plain_valid = 0
prefill_valid = 0

print("=== PLAIN INSTRUCTION (10 runs) ===")
for i in range(10):
    resp = run_prompt(plain_prompt, temperature=0.7)  # some temp variation to simulate real usage
    valid = is_valid_json(resp)
    plain_valid += valid
    print(f"Run {i+1}: valid={valid}")

# print("\n=== PREFILL (10 runs) ===")
# for i in range(10):
#     resp = run_prompt(prefill_prompt, temperature=0.7)
#     full_response = "{" + resp  # prepend the brace we seeded ourselves
#     valid = is_valid_json(full_response)
#     prefill_valid += valid
#     print(f"Run {i+1}: valid={valid}")

print("\n=== PREFILL (10 runs) ===")
for i in range(10):
    resp = run_prompt(prefill_prompt, temperature=0.7)
    print(f"\n--- Run {i+1} raw response ---")
    print(repr(resp[:150]))

    if resp.strip().startswith("{"):
        full_response = resp  # model already re-included the brace
    else:
        full_response = "{" + resp  # model continued straight into content

    valid = is_valid_json(full_response)
    prefill_valid += valid
    print(f"Run {i+1}: valid={valid}")

print(f"\nPlain instruction: {plain_valid}/10 valid JSON")
print(f"Prefill: {prefill_valid}/10 valid JSON")