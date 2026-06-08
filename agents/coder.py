from typing import Any

from langchain_core.messages import HumanMessage

from config.settings import llm, logger
from schema.state import PipelineState


async def run_coder(state: PipelineState) -> dict[str, Any]:
    """Node generating target application code based on architectural specifications."""
    logger.info(f"[Node Start]: Coder (Attempt: {state.loop_attempts + 1})")

    if state.execution_errors:
        return {}

    prompt = (
        f"Objective: {state.task}\n"
        f"Design Matrix: {state.plan}\n"
        f"RAG Parameters: {state.context}\n"
    )
    if state.loop_feedback:
        prompt += f"\nCorrect the code using this validation report:\n{state.loop_feedback}"

    response = await llm.ainvoke([HumanMessage(content=prompt)])
    return {
        "code": str(response.content),
        "loop_attempts": state.loop_attempts + 1,
    }
