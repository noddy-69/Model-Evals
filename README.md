# Model Evals

A small evaluation pipeline for testing local language models on Instagram DM replies for Urban Wear. It compares generated replies with expected behavior across English, Hindi, and Hinglish test cases, then scores each reply with a structured evaluator.

## How it works

1. `main.py` loads the business context and golden dataset, then generates replies with Ollama models (`qwen2.5:0.5b`, `llama3.2:1b`, and `gemma3:4b`).
2. `evaluator.py` reads `model_outputs.csv` and scores each reply on factual correctness, language matching, relevance, naturalness, and conciseness. It calculates a weighted score and marks results PASS at 70 or above.
3. `final_results.csv` contains the model outputs and evaluation scores.

The evaluator client in `OpenAI_model.py` is a local ChatGPT subscription client created earlier using ChatGPT OAuth. It is not an OpenAI API-key client. The client implementation is kept in the separate `project-brief-reusable-chatgpt-connector-for` project and is imported from that local checkout. Set up that connector and its OAuth login separately before running the evaluation step; do not commit OAuth tokens or session files.

## Project files

- `main.py` — generates candidate replies using Ollama.
- `evaluator.py` — evaluates generated replies with structured scores.
- `OpenAI_model.py` — configures the local ChatGPT OAuth client used by the evaluator.
- `prompts.json` — generation and evaluation prompts.
- `data/business_context.json` — Urban Wear business facts used as grounding context.
- `data/golden_dataset.json` — test cases and expected behaviors.
- `model_outputs.csv` — generated replies.
- `final_results.csv` — evaluation results.

## Requirements

- Python 3.10 or newer
- Ollama installed and running, with the three models listed in `main.py` pulled locally
- The separate local ChatGPT OAuth connector project, configured and authenticated

Install Python packages in a virtual environment:

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

The ChatGPT OAuth connector is a separate local dependency and is not installed by `requirements.txt`.

## Run

Run from the project root so the relative data and CSV paths resolve correctly:

```bash
python main.py
python evaluator.py
```

`main.py` writes `model_outputs.csv`; `evaluator.py` then reads that file and writes `final_results.csv`.

## Scoring

Each metric is stored as an integer from 0 to 5 by the current Pydantic schema. The evaluator prompt asks for scores from 1 to 5. The weighted score uses these weights:

| Metric | Weight |
| --- | ---: |
| Factual correctness | 30% |
| Language matching | 25% |
| Relevance | 20% |
| Naturalness | 15% |
| Conciseness | 10% |

A weighted score of 70 or above is marked `PASS`.

