from typing import Optional

from pydantic import BaseModel


class Artifact(BaseModel):
    """Represents a build artifact in Jenkins."""

    displayPath: str | None = None
    fileName: str
    relativePath: str


class Build(BaseModel):
    number: int
    url: str

    timestamp: int = None
    duration: int = None
    estimatedDuration: int = None

    building: bool = None
    result: str | None = None
    artifacts: list[Artifact] | None = None

    nextBuild: Optional['Build'] = None
    previousBuild: Optional['Build'] = None


class BuildReplay(BaseModel):
    scripts: list[str]
