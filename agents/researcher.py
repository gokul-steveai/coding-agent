import asyncio
from typing import Any

from config.settings import RESEARCHER_DELAY, logger
from schema.state import PipelineState


def compute_local_embeddings(query: str) -> str:
    """Emulates local CPU/GPU vector math inside an isolated OS worker thread."""
    import time

    time.sleep(RESEARCHER_DELAY)
    return "Context: Architecture must utilize Python 3.13, type hints, and decoupled logic."


async def run_researcher(state: PipelineState) -> dict[str, Any]:
    """Safely handles CPU-bound operations via asyncio.to_thread to keep the API non-blocking."""
    logger.info("[Node Start]: Researcher")
    try:
        context_data = await asyncio.to_thread(
            compute_local_embeddings, state.task
        )
        return {"context": context_data}
    except Exception as err:
        return {
            "execution_errors": [
                f"Researcher node execution failed: {str(err)}"
            ]
        }
