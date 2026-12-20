import json

from .prompts import SYSTEM

MODEL = "gpt-4o-mini"
ALLOWED = {"high", "medium", "low"}
FIELDS = ("file", "severity", "category", "issue", "fix")


def parse_findings(text):
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
            raise TypeError("findings must be a list")
   # if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
      #  raise ValueError("findings must be a list")
    return [
        {k: str(f.get(k, ""))[:500] for k in FIELDS}
        for f in data["findings"]
        if isinstance(f, dict) and f.get("severity") in ALLOWED
    ]


def review(client, diff):
    resp = client.chat.completions.create(
        model=MODEL,
        max_tokens=1200,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"<diff>\n{diff}\n</diff>"},
        ],
    )
    if isinstance(resp, str):
        raise RuntimeError(f"Unexpected string response: {resp[:200]}")
    return parse_findings(resp.choices[0].message.content)
    

