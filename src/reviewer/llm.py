import json
import os
import re
import sys

import requests

from .prompts import SYSTEM

URL = os.environ.get("LLM_URL") or "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
MODEL = os.environ.get("LLM_MODEL") or "gemini-3.5-flash-lite"
ALLOWED = {"high", "medium", "low"}
FIELDS = ("file", "severity", "category", "issue", "fix")

FENCE = re.compile(r"^```(?:json)?\s*|\s*```$")

def parse_findings(text):
    text = FENCE.sub("", text.strip()).strip()
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        raise TypeError("findings must be a list")
    results = []
    for f in data["findings"]:
        if not isinstance(f, dict):
            continue
        severity = str(f.get("severity", "")).lower()
        if severity not in ALLOWED:
            continue
        item = {k: str(f.get(k, ""))[:500] for k in FIELDS}
        item["severity"] = severity
        item["source"] = "model"
        results.append(item)
    return results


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
    if os.environ.get("LLM_DEBUG"):
        print(content[:1500], file=sys.stderr)
    return parse_findings(content)