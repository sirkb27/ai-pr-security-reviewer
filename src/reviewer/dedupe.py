CANON = (
    ("deserial", "deserialization"),
    ("command", "command-injection"),
    ("shell", "command-injection"),
    ("code inj", "code-injection"),
    ("eval", "code-injection"),
    ("tls", "tls"),
    ("ssl", "tls"),
    ("transport", "tls"),
    ("secret", "secret"),
    ("iam", "iam"),
    ("permission", "iam"),
)


def canon(category):
    lowered = category.lower()
    for needle, key in CANON:
        if needle in lowered:
            return key
    return lowered


def merge(rule_findings, model_findings):
    rule_keys = {(f["file"], canon(f["category"])) for f in rule_findings}
    model_keys = {(f["file"], canon(f["category"])) for f in model_findings}

    merged = [f for f in rule_findings if (f["file"], canon(f["category"])) not in model_keys]
    for finding in model_findings:
        item = finding
        if (finding["file"], canon(finding["category"])) in rule_keys:
            item = {**finding, "source": "rule + model"}
        merged.append(item)
    return merged