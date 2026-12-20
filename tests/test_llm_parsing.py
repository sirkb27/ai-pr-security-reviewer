import json
from unittest.mock import MagicMock

import pytest

from reviewer.llm import parse_findings, review


def fake_client(content):
    client = MagicMock()
    message = MagicMock(content=content)
    client.chat.completions.create.return_value.choices = [MagicMock(message=message)]
    return client


GOOD = json.dumps({"findings": [{
    "file": "a.py", "severity": "high", "category": "x", "issue": "y", "fix": "z"}]})


def test_valid_response():
    assert review(fake_client(GOOD), "diff")[0]["file"] == "a.py"


def test_malformed_response_raises():
    with pytest.raises(ValueError):
        parse_findings("not json")

def test_findings_not_a_list_raises():
    with pytest.raises(TypeError):
        parse_findings('{"findings": "oops"}')

def test_bad_severity_dropped():
    text = json.dumps({"findings": [{"file": "a", "severity": "apocalyptic"}]})
    assert parse_findings(text) == []

def test_string_response_raises():
    client = MagicMock()
    client.chat.completions.create.return_value = "oops"
    with pytest.raises(RuntimeError):
        review(client, "diff")