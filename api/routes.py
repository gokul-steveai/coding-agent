from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from config.settings import logger
from graph.workflow import runtime_engine
from schema.state import PipelineState

router = APIRouter(
    prefix="/api/v2/orchestrator", tags=["AI Orchestration Engine"]
)


class JobRequest(BaseModel):
    task: str = Field(
        ...,
        min_length=15,
        examples=["Write an async connection pooler for Redis in Python 3.13"],
    )


class JobResponse(BaseModel):
    execution_status: str
    compiled_asset: str | None
    operational_history_loops: int
    system_telemetry_errors: list[str]


@router.post("/compute", response_model=JobResponse)
async def execute_pipeline_task(payload: JobRequest):
    """Executes multi-agent graph pipelines safely via HTTP transaction protocols."""
    session_config = {"configurable": {"thread_id": "production_http_worker"}}
    input_state = PipelineState(task=payload.task)

    try:
        output_state = await runtime_engine.ainvoke(
            input_state.model_dump(), config=session_config
        )
        has_errors = len(output_state.get("execution_errors", [])) > 0

        return JobResponse(
            execution_status=(
                "CRITICAL_FAILURE" if has_errors else "COMPILATION_SUCCESS"
            ),
            compiled_asset=(
                output_state.get("code") if not has_errors else None
            ),
            operational_history_loops=output_state.get("loop_attempts", 0),
            system_telemetry_errors=output_state.get("execution_errors", []),
        )
    except Exception as exc:
        logger.critical(f"Pipeline crashed globally: {str(exc)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)
        )


@router.get("/stream-telemetry")
async def stream_pipeline_telemetry(task: str):
    """Streams graph mutations back to connected UI clients using Server-Sent Events (SSE)."""
    session_config = {
        "configurable": {"thread_id": "production_stream_worker"}
    }
    initial_payload = PipelineState(task=task).model_dump()

    async def telemetry_generator() -> AsyncGenerator[str, None]:
        try:
            async for event in runtime_engine.astream_events(
                initial_payload, session_config, version="v2"
            ):
                if (
                    event.get("event") == "on_chain_end"
                    and event.get("name") == "LangGraph"
                ):
                    yield f"event: mutation_snapshot\ndata: {event['data'].get('output', {})}\n\n"
        except Exception as err:
            yield f"event: fatal_stream_error\ndata: {str(err)}\n\n"

    return StreamingResponse(
        telemetry_generator(), media_type="text/event-stream"
    )
