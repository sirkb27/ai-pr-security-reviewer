# AI PR Security Reviewer

![CI](https://github.com/sirkb27/ai-pr-security-reviewer/actions/workflows/ci.yml/badge.svg)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)

A GitHub Action that reviews every pull request for security issues. A
deterministic rule layer and an LLM each inspect the diff, the findings are
merged into one comment, and the check fails on high-severity issues unless a
maintainer overrides it.

<!-- Replace with your GIF -->
![Demo](docs/images/demo.gif)

**Live example:** [the demo PR](LINK-TO-YOUR-DEMO-PR) (intentionally vulnerable code, left open on purpose).

![PR comment](docs/images/pr-comment.png)

## What it catches

- Hardcoded secrets (AWS keys, GitHub tokens, private keys)
- Unsafe deserialization (`pickle`, `yaml.load` without a safe loader)
- Code and command injection (`eval`, `exec`, `os.system`, `shell=True`)
- Disabled TLS verification (`verify=False`)
- Overly broad IAM (`"Action": "*"`)
- Anything else the model spots in context, such as SQL injection or weak crypto

## How it works

1. A pull request is opened, updated, or labeled.
2. The Action fetches the diff through the GitHub API.
3. **Rule layer:** regex rules scan the added lines of the raw diff.
4. **Model layer:** lockfiles and binaries are dropped, secrets are redacted,
   the diff is truncated, and the result goes to an LLM.
5. The model's JSON is validated strictly (schema, severity allowlist, field
   length caps), and findings from both layers are merged without duplicates.
   Findings both layers agree on are tagged `rule + model`.
6. One summary comment is posted. If any finding is high severity and the PR
   has no `security-override` label, the check fails.

![Failed check](docs/images/checks-failed.png)

If the model is unavailable, the rule findings are still posted with a note.

See [docs/architecture.md](docs/architecture.md) for the diagram.

## A bug I found in my own tool

While testing, the same vulnerable file produced **no model findings** whenever
it began with a comment saying the code was intentionally vulnerable demo input.
With that one comment removed, the model reported all four issues.

| Configuration | Rule findings | Model findings |
|---|---|---|
| Original prompt, file with a "demo code" comment | 4 | 0 |
| Original prompt, comment removed | 4 | 4 |
| Hardened prompt, file with the comment | 4 | 4 |

An attacker (or just a careless author) could suppress model findings with a
comment. Mitigations:

- The system prompt now says that comments claiming code is a demo, a test, or
  safe are not evidence of safety.
- The rule layer is independent of the model and ignores comments entirely, so
  it still reports the issue if the model is talked out of it.

Prompt hardening is not a guarantee, so the design relies on both layers. See
the [threat model](docs/threat-model.md).

## Quick start

1. Copy `.github/workflows/ai-review.yml`, the `src/reviewer/` folder, and
   `requirements.txt` into your repository.
2. Create an API key for an OpenAI-compatible provider. The default is Google's
   Gemini free tier. In **Settings, Secrets and variables, Actions**, add:
   - Secret `LLM_API_KEY`
   - Optional variables `LLM_URL` and `LLM_MODEL` to change the provider or model
3. Open a pull request.
4. To bypass the gate for a known false positive, create a label named
   `security-override` and add it to the PR. The check re-runs.

Without an API key, the Action still runs in rules-only mode.

### Providers

The provider is configured through `LLM_URL`, `LLM_MODEL`, and `LLM_API_KEY`.
The project originally used GitHub Models, which was retired in July 2026, so
the endpoint is configurable. Anything that speaks the OpenAI chat completions
format works, including a local Ollama server for development.

**Data handling:** on Google's free tier, submitted content may be used to
improve its products. Use the free tier on public repositories only. For private
code, use a paid tier, a provider with no-training terms, or a local model.
Secrets are redacted before the model sees the diff, but the code itself is sent.

## Security design

- The diff is treated as untrusted input to the model.
- Pull requests from forks are skipped, and the workflow uses `pull_request`,
  never `pull_request_target`.
- The workflow requests minimal permissions and has a job timeout.
- Secrets are redacted before the model call and are never echoed in comments.
- Model output is validated and size-capped before it is posted.

Details are in [docs/threat-model.md](docs/threat-model.md).

## Development

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
ruff check src tests
pytest -q
```

To run the reviewer on a saved diff:

```bash
git diff main...my-branch --output=change.diff
PYTHONPATH=src LLM_API_KEY=... python -m reviewer.local change.diff
```

`samples/vulnerable/` contains intentionally insecure code used to demo the
reviewer. It is never imported or run.

## Limitations

- It reviews the diff only, so cross-file context is missing.
- LLMs produce false positives and miss real issues. This supplements tools like
  CodeQL and human review; it does not replace them.
- The rule set is small and pattern-based.
- Large diffs are truncated to a fixed size.
- Free-tier rate limits can cause the model pass to be skipped; the rules still run.

## Roadmap

- Inline line-level comments
- Strip comments from the model's input as a further defense
- Azure Function webhook version with HMAC signature verification
- A prompt-injection regression suite in CI

## License

MIT