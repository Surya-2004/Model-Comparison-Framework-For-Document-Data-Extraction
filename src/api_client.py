"""
api_client.py - OpenRouter API communication layer.

Provides query_openrouter() with automatic retry and exponential backoff to
handle rate-limit (429) and transient server errors (5xx).
"""

from __future__ import annotations

import random
import time
from typing import Dict, List, Optional

import requests


OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
REQUEST_TIMEOUT = 120  # seconds

# HTTP status codes that warrant a retry
_RETRYABLE_STATUS = {429, 500, 502, 503, 524}
_BASE_BACKOFF = 2      # seconds; doubled on each attempt
_MAX_RETRIES = 4       # total attempts = 1 + MAX_RETRIES


def query_openrouter(
    prompt: str,
    model: str,
    api_key: str,
    system_prompt: Optional[str] = None,
    images: Optional[List[str]] = None,
    max_retries: int = _MAX_RETRIES,
) -> Dict:
    """
    Send *prompt* to *model* via the OpenRouter API.

    Automatically retries on rate-limit (429) and transient server errors (5xx)
    using exponential backoff with jitter.

    Args:
        prompt:        User-facing text prompt.
        model:         OpenRouter model identifier (e.g. "openai/gpt-4o").
        api_key:       OpenRouter API key.
        system_prompt: Optional system-level instruction.
        images:        Optional list of base64-encoded PNG strings (vision input).
        max_retries:   Maximum number of retry attempts after the initial call.

    Returns:
        Dict with keys:
            success (bool)  - True if the API call succeeded.
            content (str)   - Model response text (when success=True).
            model   (str)   - Model identifier echoed back.
            usage   (dict)  - Token usage reported by the API.
            error   (str)   - Error description (when success=False).
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com",
    }

    messages: List[Dict] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})

    if images:
        content: List[Dict] = [{"type": "text", "text": prompt}]
        for b64_img in images:
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{b64_img}"},
            })
        messages.append({"role": "user", "content": content})
    else:
        messages.append({"role": "user", "content": prompt})

    payload = {"model": model, "messages": messages}

    last_error = "Unknown error"
    for attempt in range(max_retries + 1):
        try:
            response = requests.post(
                OPENROUTER_URL, headers=headers, json=payload, timeout=REQUEST_TIMEOUT
            )

            # Retryable HTTP errors
            if response.status_code in _RETRYABLE_STATUS:
                last_error = f"HTTP {response.status_code}"
                if attempt < max_retries:
                    wait = _backoff(attempt, response)
                    print(f" [HTTP {response.status_code} - retrying in {wait:.1f}s]", flush=True)
                    time.sleep(wait)
                    continue
                return {"success": False, "error": last_error, "model": model}

            response.raise_for_status()
            result = response.json()

            if "choices" in result and result["choices"]:
                return {
                    "success": True,
                    "content": result["choices"][0]["message"]["content"],
                    "model": model,
                    "usage": result.get("usage", {}),
                }
            return {
                "success": False,
                "error": "Unexpected API response format (no choices returned)",
                "model": model,
            }

        except requests.exceptions.Timeout:
            last_error = "Request timed out"
            if attempt < max_retries:
                wait = _backoff(attempt)
                print(f" [timeout - retrying in {wait:.1f}s]", flush=True)
                time.sleep(wait)
        except requests.exceptions.RequestException as exc:
            last_error = str(exc)
            # Only retry on connection-level errors, not 4xx client errors
            if attempt < max_retries and _is_transient(exc):
                wait = _backoff(attempt)
                print(f" [network error - retrying in {wait:.1f}s]", flush=True)
                time.sleep(wait)
            else:
                return {"success": False, "error": last_error, "model": model}

    return {"success": False, "error": last_error, "model": model}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _backoff(attempt: int, response: Optional[requests.Response] = None) -> float:
    """
    Return seconds to wait before the next attempt.

    Respects Retry-After header when present (common on 429 responses).
    Otherwise uses exponential backoff with jitter: 2^attempt + rand(0, 1).
    """
    if response is not None:
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return float(retry_after) + random.uniform(0, 0.5)
            except ValueError:
                pass
    return (_BASE_BACKOFF ** attempt) + random.uniform(0, 1)


def _is_transient(exc: requests.exceptions.RequestException) -> bool:
    """Return True for connection-level errors that are worth retrying."""
    return isinstance(
        exc,
        (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
            requests.exceptions.ChunkedEncodingError,
        ),
    )
