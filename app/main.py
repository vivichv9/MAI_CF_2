"""Expose a thin FastAPI wrapper over an Ollama model endpoint."""

from __future__ import annotations

import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")

app = FastAPI(title="MAI Lab 2 NLP API", version="1.0.0")


class GenerateRequest(BaseModel):
    """Represent a user prompt accepted by the API."""

    prompt: str = Field(..., min_length=1, description="Prompt sent to the LLM.")


class GenerateResponse(BaseModel):
    """Represent the generated response returned to the caller."""

    model: str
    prompt: str
    response: str


@app.get("/health")
async def health() -> dict[str, str]:
    """Return a lightweight health response for Docker checks."""
    return {"status": "ok", "model": OLLAMA_MODEL}


@app.post("/generate", response_model=GenerateResponse)
async def generate(payload: GenerateRequest) -> GenerateResponse:
    """Forward a prompt to the configured Ollama model and return the text response."""
    async with httpx.AsyncClient(timeout=180.0) as client:
        try:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={"model": OLLAMA_MODEL, "prompt": payload.prompt, "stream": False},
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=502, detail=f"Ollama request failed: {exc}") from exc

    body = response.json()
    return GenerateResponse(model=OLLAMA_MODEL, prompt=payload.prompt, response=body.get("response", "").strip())

