from reviewer.patterns import scan_diff

DIFF = """diff --git a/bad.py b/bad.py
+++ b/bad.py
@@ -0,0 +1,2 @@
+import pickle
+def load(d): return pickle.loads(d)
"""


def test_pickle_flagged():
    findings = scan_diff(DIFF)
    assert findings and findings[0]["file"] == "bad.py"
    assert findings[0]["severity"] == "high" and findings[0]["source"] == "rule"


def test_removed_lines_ignored():
    assert scan_diff("+++ b/a.py\n-x = pickle.loads(y)\n") == []


def test_secret_not_echoed():
    key = "AKIA" + "IOSFODNN7EXAMPLE"
    out = scan_diff(f"+++ b/a.py\n+k = '{key}'\n")
    assert out and key not in str(out)


def test_tests_directory_ignored():
    assert scan_diff("+++ b/tests/x.py\n+eval(x)\n") == []


def test_markdown_skips_code_rules():
    assert scan_diff("+++ b/README.md\n+use shell=True here\n") == []


def test_secret_flagged_in_markdown():
    key = "AKIA" + "IOSFODNN7EXAMPLE"
    assert scan_diff(f"+++ b/README.md\n+{key}\n")