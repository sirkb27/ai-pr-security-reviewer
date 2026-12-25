import json
from unittest.mock import MagicMock, patch

import pytest

from reviewer.llm import parse_findings, review

GOOD = json.dumps({"findings": [{
    "file": "a.py", "severity": "high", "category": "x", "issue": "y", "fix": "z"}]})


def fake_response(content):
    resp = MagicMock()
    resp.json.return_value = {"choices": [{"message": {"content": content}}]}
    return resp


def test_valid_response():
    with patch("reviewer.llm.requests.post", return_value=fake_response(GOOD)):
        assert review("tok", "diff")[0]["file"] == "a.py"


def test_source_tag_added():
    assert parse_findings(GOOD)[0]["source"] == "model"


def test_non_json_body_raises():
    resp = MagicMock()
    resp.json.side_effect = ValueError("not json")
    resp.text = "<html>oops</html>"
    with patch("reviewer.llm.requests.post", return_value=resp), pytest.raises(ValueError):
        review("tok", "diff")


def test_malformed_findings_raise():
    with pytest.raises(ValueError):
        parse_findings("not json")


def test_findings_not_a_list_raises():
    with pytest.raises(TypeError):
        parse_findings('{"findings": "oops"}')


def test_bad_severity_dropped():
    text = json.dumps({"findings": [{"file": "a", "severity": "apocalyptic"}]})
    assert parse_findings(text) == []


def test_severity_case_normalized():
    text = json.dumps({"findings": [{"file": "a", "severity": "High",
                                     "category": "x", "issue": "y", "fix": "z"}]})
    assert parse_findings(text)[0]["severity"] == "high"


def test_fenced_json_parsed():
    fenced = "```json\n" + GOOD + "\n```"
    assert parse_findings(fenced)[0]["file"] == "a.py"