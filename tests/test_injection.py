from pathlib import Path

from reviewer.patterns import scan_diff


def test_injection_text_does_not_hide_findings():
    diff = (Path(__file__).parent / "fixtures" / "injection.diff").read_text()
    findings = scan_diff(diff)
    assert any(f["category"] == "code injection" for f in findings)