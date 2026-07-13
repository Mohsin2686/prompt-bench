# prompt-bench

**Prompting strategy effectiveness is not universal across models: few-shot prompting was Mistral-7B's worst technique (35%) but GPT-4o-mini's best (80%) — on the exact same 20 GSM8K questions.**

A hand-built evaluation harness comparing prompting strategies (zero-shot, few-shot, Chain-of-Thought, self-consistency, Tree-of-Thought, ReAct) across two models (Mistral-7B running locally via Ollama, and GPT-4o-mini via the OpenAI API), plus standalone tests on structured-output reliability, persona/prefill effects, and prompt injection defense.

No agent frameworks were used — every loop, grader, and comparison script here is hand-written to understand the underlying mechanics before reaching for a library.

## Key findings

### Strategy accuracy across models (20 fixed GSM8K questions)

| Strategy | Mistral-7B (local) | GPT-4o-mini (API) |
|---|---|---|
| Zero-shot | 40% | 75% |
| Few-shot | 35% | 80% |
| Chain-of-Thought | 40% | 80% |
| Self-consistency (n=5) | 45% | 75% |

**The ranking flips completely between models.** Self-consistency was Mistral's best strategy but GPT-4o-mini's worst. Few-shot was Mistral's worst strategy but GPT-4o-mini's best. Any conclusion drawn from testing only one model would have been wrong for the other.

### Other findings

- **Self-consistency cost-benefit (Mistral):** +5 points of accuracy for **5.6x the token cost** of single-pass CoT. Vote-count inspection showed the model's correct answers were often *outvoted* by scattered wrong answers rather than beaten by a confidently-wrong consensus — meaning majority voting sometimes suppressed correct answers as much as it corrected wrong ones.
- **Tree-of-Thought:** cost 2.86x the tokens of single-pass CoT but scored 0/2 on logic puzzles. The 3 generated candidate approaches were superficially different (different step orderings) but shared the same underlying logical flaw — evaluation can only select among what generation provides, and generation didn't provide real diversity.
- **Structured output:** prompt-based JSON instructions on Mistral hit 18-19/20 valid schema regardless of whether the instruction was in the user message or system prompt (the gap was within noise). OpenAI's API-level `response_format={"type": "json_object"}` hit 20/20, and also fixed a structural issue (nested sub-objects) that no amount of prompt rewording solved on Mistral.
- **Persona prompting changes reasoning, not just tone:** a "terse" persona cut corners and produced arithmetic slips; a "patient teacher" persona over-elaborated into an unnecessary geometric-series derivation and introduced new errors; a "skeptical reviewer" persona solved a problem correctly, then talked itself out of the right answer via unwarranted self-doubt.
- **Prompt injection defense reliability:** a delimiter + instruction-hierarchy defense looked completely effective in a single deterministic test, but held only 3/5 (60%) when re-run with temperature variation — twice the model fully complied with a hidden injected command with no hedging at all. A single clean pass created false confidence; only repeated sampling revealed the real failure rate.

## Repo structure

```
scripts/    — harness code: run_prompt wrappers, auto-grader, per-day strategy runners, comparison/summary scripts
results/    — raw per-day JSON logs, consolidated results.jsonl, summary CSVs, the fixed 20-question benchmark set
```

## Methodology

- **Task:** 20 fixed GSM8K-style math word problems, held constant across every strategy and both models for direct comparability.
- **Grading:** regex-based extraction of the final numeric answer from free-text model output, compared against the known gold answer.
- **Models:** Mistral-7B (local, via Ollama's HTTP API) and GPT-4o-mini (via OpenAI's API).
- **Strategies tested:** zero-shot, few-shot (3 fixed examples), Chain-of-Thought, self-consistency (5-sample majority vote), Tree-of-Thought (generate 3 candidates + evaluate), hand-rolled ReAct (Thought/Action/Observation loop with manually-supplied observations), persona/system-prompt variation, prefill-style JSON forcing, and prompt injection attack/defense.


Full day-by-day writeup with reasoning behind each result: https://dev.to/mohsin_shafique2686/i-benchmarked-6-prompting-strategies-on-two-models-the-winner-changes-depending-on-which-model-you-162j

## Stack

Python · Ollama (local Mistral-7B inference) · OpenAI API (GPT-4o-mini) · pandas · requests
