from typing import TypedDict
from langgraph.graph import StateGraph, END
from agent import summarize_text, generate_followup


class GraphState(TypedDict):
    text: str
    result: str


def summarize_node(state):
    return {
        "result": summarize_text(state["text"])
    }


def followup_node(state):
    return {
        "result": generate_followup(state["text"])
    }


def build_summarize_graph():
    graph = StateGraph(GraphState)
    graph.add_node("summarize", summarize_node)
    graph.set_entry_point("summarize")
    graph.add_edge("summarize", END)
    return graph.compile()


def build_followup_graph():
    graph = StateGraph(GraphState)
    graph.add_node("followup", followup_node)
    graph.set_entry_point("followup")
    graph.add_edge("followup", END)
    return graph.compile()