import re

SECRET_PATTERNS = [
    r"AKIA[0-9A-Z]{16}",
    r"gh[pousr]_[A-Za-z0-9]{36,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
]
SKIP = ("package-lock.json", "yarn.lock", "poetry.lock", ".min.js", ".png", ".jpg", ".svg")
MAX_CHARS = 30000


def redact(text):
    for pattern in SECRET_PATTERNS:
        text = re.sub(pattern, "[REDACTED]", text)
    return text


def drop_noise(diff):
    out, keep = [], True
    for line in diff.splitlines():
        if line.startswith("diff --git"):
            keep = not any(line.rstrip().endswith(s) for s in SKIP)
        if keep:
            out.append(line)
    return "\n".join(out)


def prepare_diff(diff):
    return redact(drop_noise(diff))[:MAX_CHARS]