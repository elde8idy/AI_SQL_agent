"""The graph: four nodes, three conditional edges, one bounded retry.

This file is what replaced the if/else inside the old answer_question(). The
steps are the same four steps; what changed is that the path between them is
data. A routing function reads the state and returns the name of the next
node, and LangGraph follows it.
"""


from dataclasses import dataclass

import pandas as pd
from langgraph.graph import END,START , StateGraph

from app.agent.nodes import execute_sql, generate_sql, repair, validate_sql
from app.agent.state import AgentState
MAX_ATTEMPTS = 2


@dataclass
class Answer:
    """What one question produced: the SQL, the rows, and how many tries."""

    question: str
    sql: str
    rows: pd.DataFrame
    attempts: int

def after_validate(state: AgentState) -> str:
    """A rejected query goes to repair; a clean one goes to the database."""
    return "repair" if state.get("error") else "execute"

def after_execute(state: AgentState) -> str:
    """A database error gets a repair; rows end the run."""
    return "repair" if state.get("error") else END


def after_repair(state: AgentState) -> str:
    """Another attempt only while there is budget left."""
    return "generate_sql" if state.get("attempts", 0) < MAX_ATTEMPTS else END

def build_graph():
    """Wire the nodes and return a compiled graph.

    add_conditional_edges takes three things: the node the decision comes
    after, the function that makes the decision, and a map from what that
    function returns to the node to run. The map is the part that makes the
    flow readable: every possible next step is listed in one place.
    """
    graph = StateGraph(AgentState)

    graph.add_node("generate_sql", generate_sql)
    graph.add_node("validate", validate_sql)
    graph.add_node("execute", execute_sql)
    graph.add_node("repair", repair)

    graph.add_edge(START, "generate_sql")
    graph.add_edge("generate_sql", "validate")

    graph.add_conditional_edges(
            "validate", after_validate, {"execute": "execute", "repair": "repair"}
        )
    graph.add_conditional_edges(
            "execute", after_execute, {"repair": "repair", END: END}
        )
    graph.add_conditional_edges(
            "repair", after_repair, {"generate_sql": "generate_sql", END: END}
        )
    return graph.compile()


_compiled = None
def get_graph():
    """Compile once per process. Compiling is cheap but not free, and the
    graph never changes at runtime."""
    global _compiled
    if _compiled is None:
        _compiled = build_graph()
    return _compiled
def answer_question(question: str) -> Answer:
    """The one function the UI and the API both call.

    invoke() runs the graph to the end and returns the final state. If that
    state still holds an error, the run failed twice and the caller hears the
    real exception, which is what the screens already know how to show.
    """
    state = get_graph().invoke({"question": question, "attempts": 0})

    if state.get("error"):
        raise state["error"]

    return Answer(
        question=question,
        sql=state["sql"],
        rows=state["rows"],
        attempts=state["attempts"],
    )