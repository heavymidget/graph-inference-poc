import httpx
from fastapi import HTTPException

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen3:8b"


def call_model(prompt: str) -> str:
    try:
        response = httpx.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
            },
            timeout=120.0,
        )
        response.raise_for_status()
    except httpx.ConnectError:
        raise HTTPException(
            status_code=502,
            detail="Cannot connect to Ollama. Is it running at localhost:11434?",
        )
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Ollama returned {exc.response.status_code}: {exc.response.text}",
        )

    return response.json()["response"]
