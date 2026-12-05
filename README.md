# Grounded or Not

A lightweight Python 3.10+ command-line checker that compares sentence-level claims in an AI-generated answer with a reference document. It uses deterministic token overlap and explicit checks for negation and numbers; it makes no network or LLM calls.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

Pass text directly:

```powershell
python main.py --reference "Customers can return unused products within 30 days." --answer "Customers can return unused products within 30 days."
```

Or pass UTF-8 text files:

```powershell
python main.py --reference-file policy.txt --answer-file answer.txt
```

The command prints JSON with one result per sentence-level claim, an explanation, matching evidence, and summary counts. `examples/sample_cases.json` contains the three assessment examples.

## Test

```powershell
python -m pytest
```

## Verdicts and limitations

- `SUPPORTED`: the claim's key terms, conditions, and explicit numbers are covered by a reference sentence.
- `PARTIAL`: the reference overlaps meaningfully, but a number, polarity, or other detail is missing or conflicts.
- `UNSUPPORTED`: there is no meaningful matching evidence, or only a small amount of incidental overlap.

This is a transparent lexical baseline, not a full natural-language inference system. It can miss paraphrases, misunderstand scope, dates, units, exceptions, or complex negation, and may return `PARTIAL` where a human would reach a firmer conclusion. Sentence splitting does not reliably separate every compound statement. Treat results as review assistance, not proof of factuality.
