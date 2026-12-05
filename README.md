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

## Web interface

Launch the Streamlit interface locally:

```powershell
streamlit run app.py
```

Paste the reference document and generated answer into the two text areas, then select **Verify answer**. The page displays summary counts, each claim's verdict and explanation, matching reference evidence, and the complete structured JSON. The interface calls `src.checker.verify_answer`; it does not contain a second copy of the verification logic.

### Deploy with Streamlit Community Cloud

1. Push this repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository and choose `app.py` as the entrypoint.
3. Deploy. Streamlit installs the dependencies from `requirements.txt`.

No secrets or external API credentials are needed. For another hosting provider, install `requirements.txt` and use `streamlit run app.py` as the start command.

## Test

```powershell
python -m pytest
```

## Verdicts and limitations

- `SUPPORTED`: the claim's key terms, conditions, and explicit numbers are covered by a reference sentence.
- `PARTIAL`: the reference overlaps meaningfully, but a number, polarity, or other detail is missing or conflicts.
- `UNSUPPORTED`: there is no meaningful matching evidence, or only a small amount of incidental overlap.

This is a transparent lexical baseline, not a full natural-language inference system. It can miss paraphrases, misunderstand scope, dates, units, exceptions, or complex negation, and may return `PARTIAL` where a human would reach a firmer conclusion. Sentence splitting does not reliably separate every compound statement. Treat results as review assistance, not proof of factuality.
