import os
import sys

from .dedupe import merge
from .llm import review
from .patterns import scan_diff
from .redact import prepare_diff
from .report import format_comment


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m reviewer.local <diff-file>")
    with open(sys.argv[1], encoding="utf-8", errors="replace") as fh:
        raw = fh.read()

        rule_findings = scan_diff(raw)
    model_findings = []
    note = ""
    try:
        model_findings = review(os.environ.get("LLM_API_KEY", ""), prepare_diff(raw))
    except Exception as exc:  # noqa: BLE001 - show the failure, keep rule findings
        note = f"LLM review failed: {type(exc).__name__}: {str(exc)[:300]}"
    print(format_comment(merge(rule_findings, model_findings), note))


if __name__ == "__main__":
    main()