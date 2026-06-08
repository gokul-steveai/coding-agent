from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from agents.coder import run_coder
from agents.planner import run_planner
from agents.researcher import run_researcher
from agents.reviewer import run_reviewer
from graph.constants import (
    CODER_NODE,
    PLANNER_NODE,
    RESEARCHER_NODE,
    REVIEWER_NODE,
)
from graph.router import conditional_validation_router
from schema.state import PipelineState


def create_graph_builder() -> StateGraph:
    """Create a StateGraph builder with PipelineState"""
    return StateGraph(PipelineState)


def add_nodes(builder: StateGraph) -> None:
    """Add nodes to the graph"""
    builder.add_node(PLANNER_NODE, run_planner)
    builder.add_node(RESEARCHER_NODE, run_researcher)
    builder.add_node(CODER_NODE, run_coder)
    builder.add_node(REVIEWER_NODE, run_reviewer)


def add_edges(builder: StateGraph) -> None:
    """Add edges to the graph"""
    builder.add_edge(START, PLANNER_NODE)
    builder.add_edge(START, RESEARCHER_NODE)
    builder.add_edge(PLANNER_NODE, CODER_NODE)
    builder.add_edge(RESEARCHER_NODE, CODER_NODE)
    builder.add_edge(CODER_NODE, REVIEWER_NODE)


def add_conditional_edges(builder: StateGraph) -> None:
    """Add conditional edges to the graph"""
    builder.add_conditional_edges(
        REVIEWER_NODE,
        conditional_validation_router,
        {CODER_NODE: CODER_NODE, END: END},
    )


def compile_graph(builder: StateGraph) -> StateGraph:
    """Compile the graph with a MemorySaver checkpointer"""
    return builder.compile(checkpointer=MemorySaver())


def visualize_graph(graph: StateGraph) -> None:
    """Visualize the graph as a Mermaid PNG"""
    graph.get_graph().draw_mermaid_png(output_file_path="graph.png")


def build_production_graph() -> StateGraph:
    """Assemble decoupled agents into a concurrent execution mesh topology"""
    builder = create_graph_builder()
    add_nodes(builder)
    add_edges(builder)
    add_conditional_edges(builder)
    app = compile_graph(builder)

    # visualize_graph(app)
    return app


runtime_engine = build_production_graph()
