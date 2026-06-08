from typing import Annotated

from pydantic import BaseModel, Field


def append_error(current: list[str], new_error: list[str]) -> list[str]:
    """
    Appends a new error to a list of errors.
    """
    return current + new_error


class PipelineState(BaseModel):
    "Unified state schema for multi agent systems"

    task: str = Field(
        ..., min_length=15, description="The task to be completed"
    )
    plan: list[str] = Field(
        ..., default_factory=list, description="The plan to be completed"
    )
    code: str = Field(default="")
    context: str = Field(default="")

    # cyclic execution fields
    loop_feedback: str = Field(default="")
    loop_attempts: int = Field(default=0)

    # Thread safe telemetry accumulator
    execution_errors: Annotated[list[str], append_error] = Field(
        default_factory=list
    )

    class Config:
        arbitrary_types_allowed = True
        extra = "forbid"
