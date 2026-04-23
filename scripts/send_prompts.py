"""Send a batch of prompts to the lab API and save CSV plus Markdown reports."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import requests


DEFAULT_API_URL = "http://localhost:8000/generate"


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for the batch inference script."""
    parser = argparse.ArgumentParser(description="Send prompts to the Lab 2 API.")
    parser.add_argument("--input", required=True, help="CSV file with a prompt column.")
    parser.add_argument("--output", required=True, help="Output CSV path.")
    parser.add_argument("--api-url", default=DEFAULT_API_URL, help="Target FastAPI endpoint.")
    return parser.parse_args()


def read_prompts(path: str | Path) -> list[str]:
    """Read prompts from a CSV file with a required `prompt` header."""
    prompts: list[str] = []
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            prompt = (row.get("prompt") or "").strip()
            if prompt:
                prompts.append(prompt)
    return prompts


def request_completion(api_url: str, prompt: str) -> str:
    """Send one prompt to the API and return the generated text."""
    response = requests.post(api_url, json={"prompt": prompt}, timeout=180)
    response.raise_for_status()
    return response.json()["response"]


def write_csv(path: str | Path, rows: list[dict[str, str]]) -> None:
    """Write batch inference rows to CSV."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["prompt", "response"])
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(csv_path: str | Path, rows: list[dict[str, str]]) -> Path:
    """Write a simple Markdown report next to the generated CSV file."""
    markdown_path = Path(csv_path).with_suffix(".md")
    lines = ["# Inference Report", "", "| Prompt | Response |", "| --- | --- |"]
    for row in rows:
        prompt = row["prompt"].replace("|", "\\|").replace("\n", "<br>")
        response = row["response"].replace("|", "\\|").replace("\n", "<br>")
        lines.append(f"| {prompt} | {response} |")
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    return markdown_path


def main() -> None:
    """Load prompts, call the API, and persist both report formats."""
    args = parse_args()
    prompts = read_prompts(args.input)
    rows = [{"prompt": prompt, "response": request_completion(args.api_url, prompt)} for prompt in prompts]
    write_csv(args.output, rows)
    markdown_path = write_markdown(args.output, rows)
    print(f"Saved CSV report to {Path(args.output)}")
    print(f"Saved Markdown report to {markdown_path}")


if __name__ == "__main__":
    main()
