from reviewer.report import format_comment


def test_empty_findings_message():
    assert "No security issues" in format_comment([])


def test_source_tag_shown():
    f = {"file": "a.py", "severity": "high", "category": "x",
         "issue": "i", "fix": "f", "source": "rule + model"}
    assert "rule + model" in format_comment([f])