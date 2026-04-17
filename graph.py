from langgraph.graph import END, START, StateGraph

from agents.reviewer import create_reviewer_node
from agents.saver import create_saver_node
from agents.writer import create_writer_node
from state import ReviewState

MAX_ROUNDS = 3


def should_continue(state: ReviewState) -> str:
    """条件边：通过则保存，未通过且达最大轮次则结束，否则继续修改。"""
    if state["approved"]:
        return "save"
    if state["round"] > MAX_ROUNDS:
        return "end"
    return "revise"


def build_graph(llm) -> StateGraph:
    """组装 StateGraph：writer → reviewer → 条件边 → saver。"""
    graph = StateGraph(ReviewState)

    writer_node = create_writer_node(llm)
    reviewer_node = create_reviewer_node(llm)
    saver_node = create_saver_node(llm)

    graph.add_node("writer", writer_node)
    graph.add_node("reviewer", reviewer_node)
    graph.add_node("saver", saver_node)

    graph.add_edge(START, "writer")
    graph.add_edge("writer", "reviewer")
    graph.add_conditional_edges(
        "reviewer",
        should_continue,
        {"save": "saver", "end": END, "revise": "writer"},
    )
    graph.add_edge("saver", END)

    return graph.compile()
