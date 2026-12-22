import json

import pytest
from pydantic import ValidationError

from skillguard.models import (
    Confidence,
    Evidence,
    Finding,
    ScanTarget,
    Severity,
    SourceFile,
    SourceType,
)


@pytest.fixture
def finding() -> Finding:
    return Finding(
        rule_id="SG001",
        severity=Severity.CRITICAL,
        confidence=Confidence.LOW,
        message="Review these references.",
        evidence=[
            Evidence(path="SKILL.md", line=1, text="  See notes  "),
            Evidence(path="docs/notes.md", text="Notes"),
        ],
        remediation="Check both files.",
    )


@pytest.mark.parametrize("source_type", list(SourceType))
def test_target_round_trip(source_type: SourceType) -> None:
    source = SourceFile(path="docs/notes.md", content="")
    target = ScanTarget(source_type=source_type, files=[source])
    assert ScanTarget.model_validate_json(target.model_dump_json()) == target


def test_finding_json_preserves_provenance(finding: Finding) -> None:
    payload = finding.model_dump_json()
    data = json.loads(payload)
    assert data["severity"] == "critical"
    assert data["confidence"] == "low"
    assert data["evidence"] == [
        {"path": "SKILL.md", "line": 1, "text": "  See notes  "},
        {"path": "docs/notes.md", "line": None, "text": "Notes"},
    ]
    assert Finding.model_validate_json(payload) == finding


@pytest.mark.parametrize("severity", list(Severity))
@pytest.mark.parametrize("confidence", list(Confidence))
def test_independent_ratings(
    finding: Finding, severity: Severity, confidence: Confidence
) -> None:
    data = finding.model_dump()
    data.update(severity=severity, confidence=confidence)
    result = Finding.model_validate(data)
    assert result.severity is severity
    assert result.confidence is confidence


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("severity", "urgent"),
        ("confidence", "critical"),
        ("rule_id", " "),
        ("message", ""),
        ("remediation", "\t"),
        ("evidence", []),
        ("unexpected", "extra"),
    ],
)
def test_invalid_finding(finding: Finding, field: str, value: object) -> None:
    with pytest.raises(ValidationError) as error:
        Finding.model_validate({**finding.model_dump(), field: value})
    assert error.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize("line", [0, -1, True, 1.5, "1"])
def test_invalid_line(line: object) -> None:
    with pytest.raises(ValidationError) as error:
        Evidence.model_validate({"path": "notes.md", "text": "Notes", "line": line})
    assert error.value.errors()[0]["loc"] == ("line",)


@pytest.mark.parametrize(
    "path",
    [
        "",
        ".",
        "a/",
        "/root",
        r"C:\notes",
        "C:notes",
        r"\\host\share",
        "../x",
        r"a\..\x",
        "a\0b",
    ],
)
def test_invalid_paths(path: str) -> None:
    with pytest.raises(ValidationError, match="source-relative"):
        SourceFile(path=path, content="")
    with pytest.raises(ValidationError, match="source-relative"):
        Evidence(path=path, text="Notes")
