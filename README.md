# AI PR Security Reviewer

A GitHub Action that reviews every pull request for security issues using a
deterministic rule layer plus an LLM (GitHub Models), then comments on the PR and
can block merges on high-severity findings.

<!-- Add a screenshot or GIF of a PR comment here -->

## What it checks

Hardcoded secrets, command injection, unsafe deserialization, `eval`/`exec`,
disabled TLS verification, and overly broad IAM policies.

## How it works

1. Fetches the PR diff through the GitHub API.
2. Runs regex rules on the raw diff.
3. Drops lockfiles and binaries, redacts secrets, truncates, and sends the diff to the model.
4. Validates the model's JSON output.
5. Posts one summary comment and fails the check on high-severity findings.

See [docs/architecture.md](docs/architecture.md) and [docs/threat-model.md](docs/threat-model.md).

## Setup

Copy `.github/workflows/ai-review.yml` and the `src/reviewer/` folder into your repo.
No secrets to configure: the workflow uses the built-in `GITHUB_TOKEN` with
`models: read` permission. Create a label named `security-override` to let
maintainers bypass the gate for a known false positive (then re-run the job).

## Run the tests

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
```

## Design decisions

- Rules and LLM are separate layers, so a model failure still yields results.
- The diff is treated as untrusted input.
- Fork PRs are skipped and `pull_request_target` is never used.
- Minimal workflow permissions and a job timeout.

## Limitations

- Reviews the diff only, so cross-file context is missing.
- LLMs produce false positives and miss issues. This supplements tools like
  CodeQL and human review; it does not replace them.
- `samples/vulnerable/` is intentionally insecure demo input.

## Roadmap

- Inline line-level comments
- Azure Function webhook version with HMAC signature verification
- Prompt-injection regression suite in CI