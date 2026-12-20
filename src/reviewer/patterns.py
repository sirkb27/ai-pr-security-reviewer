import re

# (id, severity, category, regex, message)
RULES = [
    ("aws-key", "high", "hardcoded secret", r"AKIA[0-9A-Z]{16}", "AWS access key ID committed."),
    ("gh-token", "high", "hardcoded secret", r"gh[pousr]_[A-Za-z0-9]{36,}", "GitHub token committed."),
    ("private-key", "high", "hardcoded secret", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "Private key committed."),
    ("pickle", "high", "unsafe deserialization", r"\bpickle\.loads?\(", "pickle can execute code on untrusted input."),
    ("yaml-load", "medium", "unsafe deserialization", r"\byaml\.load\((?!.*Loader=)", "yaml.load without a safe Loader."),
    ("eval-exec", "high", "code injection", r"\b(eval|exec)\(", "eval/exec on dynamic input."),
    ("shell", "high", "command injection", r"os\.system\(|shell\s*=\s*True", "Shell command execution."),
    ("tls-off", "medium", "weak transport security", r"verify\s*=\s*False", "TLS verification disabled."),
    ("iam-wildcard", "high", "overly broad IAM", r"""["']Action["']\s*:\s*["']\*["']""", "IAM policy allows all actions."),
]
COMPILED = [(i, s, c, re.compile(p), m) for i, s, c, p, m in RULES]

# Test code contains deliberately bad snippets, so don't flag it
IGNORE_PREFIXES = ("tests/",)


def scan_diff(diff):
    findings, current = [], None
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("+") and not line.startswith("+++") and current:
            if current.startswith(IGNORE_PREFIXES):
                continue
            for rule_id, sev, cat, rx, msg in COMPILED:
                if rx.search(line):
                    findings.append({
                        "file": current,
                        "severity": sev,
                        "category": cat,
                        "issue": msg,
                        "fix": f"See rule `{rule_id}`.",
                    })
    return findings