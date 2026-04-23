# Lab 2 NLP

This repository contains the second lab assignment: a minimal LLM service based on `Ollama`, `Qwen2.5:0.5b`, and `FastAPI`.

## Repository Contents

- `app/main.py`: API with `/health` and `/generate`
- `inputs/prompts.csv`: fixed set of 10 prompts
- `scripts/send_prompts.py`: batch runner and report generator
- `reports/inference_report.md`: report template

## Quick Start

Start the services:

```bash
docker compose up -d ollama lab2-api
```

Pull the model once:

```bash
docker compose --profile setup run --rm ollama-init
```

Check the API:

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d "{\"prompt\":\"Briefly explain what a cyber-physical system is.\"}"
```

Generate the final report:

```bash
python scripts/send_prompts.py --input inputs/prompts.csv --output reports/generated/inference_report.csv
```

## Checked Locally

- `ollama` starts in Docker
- `qwen2.5:0.5b` can be pulled successfully
- `lab2-api` responds to `/health` and `/generate`
- batch reports are generated in `reports/generated/`
