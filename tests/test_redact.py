from reviewer.redact import MAX_CHARS, drop_noise, prepare_diff, redact


def test_aws_key_redacted():
    key = "AKIA" + "IOSFODNN7EXAMPLE"
    assert "AKIA" not in redact(f"key = {key}")


def test_password_assignment_redacted():
    assert "hunter2hunter2" not in redact('password = "hunter2hunter2"')


def test_truncation():
    assert len(prepare_diff("x" * (MAX_CHARS + 500))) == MAX_CHARS


def test_lockfile_dropped():
    diff = (
        "diff --git a/package-lock.json b/package-lock.json\n+noise\n"
        "diff --git a/a.py b/a.py\n+keep"
    )
    out = drop_noise(diff)
    assert "noise" not in out and "keep" in out