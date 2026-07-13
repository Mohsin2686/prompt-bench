import requests

def run_prompt(prompt, model="mistral", temperature=0.0, stop=None):
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature}
    }
    if stop:
        payload["options"]["stop"] = stop
    response = requests.post("http://localhost:11434/api/generate", json=payload)
    return response.json()["response"]

react_template = """Answer the question using this exact format:
Thought: (your reasoning about what to do next)
Action: search[query]
Observation: (this will be provided to you — do not write it yourself)
... (repeat Thought/Action/Observation as needed)
Thought: I now know the answer
Final Answer: (your answer)

Question: {question}
"""

def fake_observation(action_line):
    """Manually fabricate a plausible tool result for a given Action line."""
    print(f"\n[SYSTEM] Model requested: {action_line}")
    obs = input("Type a fake Observation to feed back to the model: ")
    return obs

def run_react_loop(question, max_steps=5, model="mistral"):
    transcript = react_template.format(question=question)

    for step in range(max_steps):
        print(f"\n--- Step {step+1} ---")
        # Stop generation right after the model writes an Action line,
        # so it can't also fabricate its own Observation in the same turn.
        response = run_prompt(transcript, model=model, stop=["Observation:"])
        print(response)

        transcript += response

        if "Final Answer:" in response:
            print("\n[DONE] Model reached a final answer.")
            break

        if "Action:" in response:
            action_line = response.strip().split("\n")[-1]
            obs = fake_observation(action_line)
            transcript += f"\nObservation: {obs}\n"
        else:
            print("[WARN] No Action or Final Answer found — stopping.")
            break

    return transcript

if __name__ == "__main__":
    question = "How many moons does the planet that is fourth from the sun have?"
    final_transcript = run_react_loop(question)
    print("\n\n===== FULL TRANSCRIPT =====")
    print(final_transcript)