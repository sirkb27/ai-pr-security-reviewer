import json

import requests

from .prompts import SYSTEM

URL = "https://models.github.ai/inference/chat/completions"
MODEL = "openai/gpt-4o-mini"
ALLOWED = {"high", "medium", "low"}
FIELDS = ("file", "severity", "category", "issue", "fix")


def parse_findings(text):
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        raise TypeError("findings must be a list")
    return [
        {k: str(f.get(k, ""))[:500] for k in FIELDS}
        for f in data["findings"]
        if isinstance(f, dict) and f.get("severity") in ALLOWED
    ]


def review(token, diff):
    resp = requests.post(
        URL,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        json={
            "model": MODEL,
            "max_tokens": 1200,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"<diff>\n{diff}\n</diff>"},
            ],
        },
        timeout=60,
    )
    resp.raise_for_status()
    try:
        content = resp.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise ValueError(f"Unexpected response body: {resp.text[:200]}") from exc
    return parse_findings(content)