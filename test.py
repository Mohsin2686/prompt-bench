import json
import time
import requests
import os

def run_prompt(prompt, model="mistral", strategy="zero-shot", qid=None):
    start = time.time()
    r = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": model, "prompt": prompt, "stream": False}
    )
    
    # Move the JSON parsing inside the function
    data = r.json()
    return {
        "id": qid, 
        "strategy": strategy, 
        "prompt": prompt,
        "response": data["response"],
        "latency_s": round(time.time() - start, 2),
        "tokens": data.get("eval_count", 0)
    }


def log_result(result, path="results/results.jsonl"):
    # Extract the directory path ('results') from the file path
    dirname = os.path.dirname(path)
    
    # Create the folder if it doesn't exist
    if dirname:
        os.makedirs(dirname, exist_ok=True)
        
    with open(path, "a") as f:
        f.write(json.dumps(result) + "\n")

if __name__ == "__main__":
    # 1. Run the prompt and store the dictionary result
    result = run_prompt("What is 15% of 60?")
    print(result)
    
    # 2. Call the logging function to save it to the file
    log_result(result)
