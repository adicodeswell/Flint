from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, StateGraph
from langgraph.prebuilt import ToolNode

from flint.tools.registry import create_tools

from flint.agent.nodes import (
    make_agent,
    route,
    tool_error,
)

from flint.agent.state import AgentState

def build_graph(model, workspace):

    tools = create_tools(workspace)

    builder = StateGraph(AgentState)

    # Defining the nodes
    builder.add_node(
        "agent",
        make_agent(model, tools)
    )

    builder.add_node(
        "tools",
        ToolNode(
            tools,
            handle_tool_errors=tool_error
        )
    )

    # defining the graph
    builder.add_edge(START, "agent")

    builder.add_conditional_edges(
        "agent",
        route
    )

    builder.add_edge("tools", "agent")

    return builder.compile(
        checkpointer=InMemorySaver()
    )