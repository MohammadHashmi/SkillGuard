"""Internal data contracts. Source paths and text remain untrusted."""

from enum import StrEnum
from pathlib import PureWindowsPath
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


class SourceType(StrEnum):
    LOCAL_SKILL = "local_skill"
    EXPORTED_MCP = "exported_mcp"


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Confidence(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


def _relative_path(value: str) -> str:
    """Check path syntax without resolving or rewriting the source identifier."""
    path = PureWindowsPath(value)
    if (
        not value.strip()
        or "\x00" in value
        or path.anchor
        or ".." in path.parts
        or value.replace("\\", "/").split("/")[-1] in ("", ".")
    ):
        raise ValueError("expected a source-relative file path")
    return value


RelativePath = Annotated[str, AfterValidator(_relative_path)]
NonBlank = Annotated[str, Field(pattern=r"\S")]


class SourceFile(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    path: RelativePath
    content: str = Field(repr=False)


class ScanTarget(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    source_type: SourceType
    files: list[SourceFile]


class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    path: RelativePath
    text: str = Field(min_length=1, repr=False)
    line: Annotated[int, Field(strict=True, ge=1)] | None = None


class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    rule_id: NonBlank
    severity: Severity
    confidence: Confidence
    message: NonBlank
    evidence: list[Evidence] = Field(min_length=1)
    remediation: NonBlank
