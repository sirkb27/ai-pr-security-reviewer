ICON = {"high": "🔴", "medium": "🟠", "low": "🟡"}


def format_comment(findings, note=""):
    lines = ["### AI security review"]
    if note:
        lines.append(f"\n> {note}")
    if not findings:
        lines.append("\nNo security issues found in this diff.")
    for f in findings:
        lines.append(
             f"\n{ICON.get(f['severity'], '⚪')} **{f['severity'].upper()}** · "
             f"{f['category']} · `{f['file']}` · _{f.get('source', '')}_\n"
             f"{f['issue']}\n\n**Fix:** {f['fix']}"
        )
    lines.append("\n_Automated review. Verify findings before acting._")
    return "\n".join(lines)