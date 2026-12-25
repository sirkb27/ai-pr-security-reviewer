ICON = {"high": "🔴", "medium": "🟠", "low": "🟡"}


def format_comment(findings, note=""):
    lines = ["### AI security review"]
    if note:
        lines.append(f"\n> {note}")
    if not findings:
        lines.append("\nNo security issues found in this diff.")
    for f in findings:
        source = f.get("source", "")
        tag = f" · _{source}_" if source else ""
        lines.append(
            f"\n{ICON.get(f['severity'], '⚪')} **{f['severity'].upper()}** · "
            f"{f['category']} · `{f['file']}`{tag}\n{f['issue']}\n\n**Fix:** {f['fix']}"
        )
    lines.append("\n_Automated review. Verify findings before acting._")
    return "\n".join(lines)