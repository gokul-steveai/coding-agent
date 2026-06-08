from typing import Literal

from langgraph.graph import END

from config.settings import logger
from schema.state import PipelineState


def conditional_validation_router(
    state: PipelineState,
) -> Literal["coder_node", "__end__"]:
    """Deterministic runtime router directing the loop flow."""
    if state.execution_errors:
        return END

    match state.loop_feedback:
        case "PASSED":
            logger.info("[Graph Engine]: Verification checks passed.")
            return END
        case _:
            if state.loop_attempts >= 3:
                logger.warning(
                    "[Graph Engine]: Max retry exhaustion limit hit. Forcing pipeline exit."
                )
                return END

            logger.warning(
                f"[Graph Engine]: Bug detected. Routing back to code generation."
            )
            return "coder_node"
