import pandas as pd

df = pd.read_json("results.jsonl", lines=True)

summary = df.groupby("strategy").agg(
    accuracy=("correct", "mean"),
    avg_latency=("latency_s", "mean"),
    avg_tokens=("tokens", "mean"),
    n=("correct", "count")
)

summary["accuracy"] = (summary["accuracy"] * 100).round(1)
pd.set_option("display.width", 100)
print(summary)

summary.to_csv("week1_summary.csv")
print("\nSaved to week1_summary.csv")