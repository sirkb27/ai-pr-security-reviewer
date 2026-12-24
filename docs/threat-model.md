# Threat model

| Threat | Mitigation | Residual risk |
|---|---|---|
| Prompt injection via the diff | Diff is delimited and declared untrusted in the prompt; rule layer is independent of the model | Model may still be misled; rules cover only known patterns |
| Malicious fork PRs | Job skipped for forks; uses `pull_request`, never `pull_request_target` | Maintainer-created branches are trusted |
| Over-privileged token | Minimal `permissions`; token is the ephemeral `GITHUB_TOKEN` | Write access to PR comments |
| Secrets sent to the model | Redaction before the LLM call; secrets are not echoed in findings | Novel secret formats may slip past the patterns |
| Malformed or hostile model output | Strict JSON validation, field truncation, severity allowlist | Fallback comment instead of a model review |
| False positives | `security-override` label; findings labeled as automated | Reviewer fatigue |
| False negatives | Documented as a supplement to CodeQL and human review | Diff-only context misses cross-file issues |
| Cost or rate-limit exhaustion | Diff size cap, `max_tokens`, job timeout | Free-tier rate limits can skip the LLM pass |
Comments or docstrings that claim code is safe, a demo, or intentional suppress model findings|	Hardened system prompt; independent rule layer that ignores comments |	Prompt hardening is not a guarantee; consider stripping comments from the model's input |