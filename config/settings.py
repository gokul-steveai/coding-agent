import logging
import os

from langchain_groq import ChatGroq

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - [%(name)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger("Coding Orchestrator")

PLANNER_TIMEOUT = 10.0
RESEARCHER_DELAY = 1.2


if not os.environ.get("GROQ_API_KEY"):
    logger.error("GROQ_API_KEY not set")
    raise ValueError("GROQ_API_KEY not set")

llm = ChatGroq(
    api_key=os.environ.get("GROQ_API_KEY"),
    model=os.environ.get("MODEL_NAME", "llama-3.3-70b-versatile"),
    temperature=0.0,
).with_retry(stop_after_attempt=3)
