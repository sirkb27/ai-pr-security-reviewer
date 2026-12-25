import os

import requests

URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {os.environ['LLM_API_KEY']}",
    "Content-Type": "application/json",
}
BODY = {
    "model": "gemini-3.5-flash-lite",
    "messages": [{"role": "user", "content": 'Return JSON: {"ok": true}'}],
}

r = requests.post(URL, headers=HEADERS, json=BODY, timeout=60)
print(r.status_code, r.headers.get("content-type"), r.text[:300])