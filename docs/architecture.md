# Architecture

```mermaid
flowchart LR
    A[PR opened or updated] --> B[GitHub Action]
    B --> C[Fetch diff via API]
    C --> D[Rule scan on raw diff]
    C --> E[Drop noise + redact secrets]
    E --> F[LLM review]
    F --> G[Validate JSON output]
    D --> H[Merge findings]
    G --> H
    H --> I[Post PR comment]
    H --> J{High severity?}
    J -- yes, no override label --> K[Fail the check]
    J -- no --> L[Pass]
```

## Why rules and an LLM

- **Rules** are deterministic and cheap. They catch known patterns even when the model
  misses them, and they cannot be talked out of a finding by text inside the diff.
- **The LLM** catches context-dependent issues that regexes can't express.
- Rules run on the raw diff, before redaction, so secrets are detected but never
  sent to the model or echoed back in comments.