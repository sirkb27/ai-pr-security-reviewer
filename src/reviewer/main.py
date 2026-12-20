import os
import sys

from openai import OpenAI

from .github_client import GitHubClient
from .llm import review
from .patterns import scan_diff
from .redact import prepare_diff
from .report import format_comment


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    pr = os.environ["PR_NUMBER"]
    token = os.environ["GITHUB_TOKEN"]

    gh = GitHubClient(repo, token)
    client = OpenAI(base_url="https://models.inference.ai.azure.com", api_key=token)

    raw = gh.get_diff(pr)
    rule_findings = scan_diff(raw)  # runs on the raw diff, before redaction

    try:
        llm_findings = review(client, prepare_diff(raw))
        note = ""
    except Exception as exc:  # noqa: BLE001 - any LLM failure falls back to rules
            print(f"LLM review failed: {type(exc).__name__}: {str(exc)[:300]}", file=sys.stderr)
            llm_findings = []
            note = "LLM review unavailable; showing rule-based findings only."

    findings = rule_findings + llm_findings
    gh.post_comment(pr, format_comment(findings, note))

    if any(f["severity"] == "high" for f in findings) and os.environ.get("OVERRIDE") != "true":
        sys.exit(1)


if __name__ == "__main__":
    main()

    