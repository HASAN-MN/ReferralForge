from langgraph.graph import StateGraph, START, END
from app.agent.state import AgentState
from app.agent.nodes import draft_outreach, self_critique, route_after_critique, finalize

def build_outreach_graph() -> StateGraph:
    g = StateGraph(AgentState)
    g.add_node("draft", draft_outreach)
    g.add_node("critique", self_critique)
    g.add_node("finalize", finalize)
    g.add_edge(START, "draft")
    g.add_edge("draft", "critique")
    g.add_conditional_edges("critique", route_after_critique, {"redraft": "draft", "finalize": "finalize"})
    g.add_edge("finalize", END)
    return g.compile()