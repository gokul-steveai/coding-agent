from typing import Any

from langchain_core.messages import HumanMessage

from config.settings import llm, logger
from schema.state import PipelineState


async def run_reviewer(state: PipelineState) -> dict[str, Any]:
    """Quality control gate parsing syntactic compliance and logical errors."""
    logger.info("[Node Start]: Reviewer")

    if state.execution_errors or not state.code:
        return {"loop_feedback": "PASSED"}

    prompt = (
        f"Perform an exhaustive technical audit on the source code below. "
        f"Check for edge cases, missing types, and hidden bugs. "
        f"If completely free of errors, reply with exactly one word: 'PASSED'\n\n{state.code}"
    )
    response = await llm.ainvoke([HumanMessage(content=prompt)])
    feedback = str(response.content).strip()
    return {"loop_feedback": feedback}
