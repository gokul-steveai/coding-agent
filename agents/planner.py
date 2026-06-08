import asyncio
from typing import Any

from langchain_core.messages import HumanMessage

from config.settings import PLANNER_TIMEOUT, llm, logger
from schema.state import PipelineState


async def run_planner(state: PipelineState) -> dict[str, Any]:
    """Node responsible for breaking down the pipeline into tasks"""
    logger.info("[Start] Planning pipeline")
    prompt = f"Deconstruct this engineering task into structural code directives: {state.task}"
    try:
        response = await asyncio.wait_for(
            llm.ainvoke([HumanMessage(content=prompt)]),
            timeout=PLANNER_TIMEOUT,
        )

        return {"plan": [str(response.content)]}
    except asyncio.TimeoutError:
        logger.error("[Node Timeout]: Planner timed out.")
        return {
            "execution_errors": [
                "Planner execution exceeded safety SLA limit."
            ]
        }
