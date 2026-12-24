from reviewer.dedupe import merge


def finding(category, source):
    return {"file": "a.py", "severity": "high", "category": category,
            "issue": "i", "fix": "f", "source": source}


def test_matching_findings_merge():
    out = merge([finding("unsafe deserialization", "rule")],
                [finding("Insecure Deserialization", "model")])
    assert len(out) == 1 and out[0]["source"] == "rule + model"


def test_rule_kept_when_model_misses():
    out = merge([finding("unsafe deserialization", "rule")], [])
    assert len(out) == 1 and out[0]["source"] == "rule"


def test_unrelated_model_finding_kept():
    out = merge([finding("unsafe deserialization", "rule")],
                [finding("Path Traversal", "model")])
    assert len(out) == 2