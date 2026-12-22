from langchain_core.messages import (
    AIMessage,
    message_chunk_to_message,
)

from langgraph.config import get_stream_writer
from langgraph.graph import END

from flint.agent.state import (
    AgentState,
    MAX_BATCH,
    MAX_ROUNDS,
)

class ToolLimitError(RuntimeError):
    pass

def make_agent(model, tools):

    # model with tools - bound
    bound = model.bind_tools(tools)

    def agent(state: AgentState):

        write = get_stream_writer()

        full = None

        for chunk in bound.stream(state["messages"]):

            if full is None:
                full = chunk
            else:
                full += chunk

            if chunk.text:
                write(("text", str(chunk.text)))

        if full is None:
            raise ValueError("Empty model stream")

        reply = message_chunk_to_message(full)

        if not isinstance(reply, AIMessage):
            raise ValueError("Invalid model response")

        if reply.invalid_tool_calls:
            raise ValueError("Malformed tool calls")

        calls = reply.tool_calls

        if not calls and not reply.text.strip():
            raise ValueError("Empty answer")

        rounds = state.get("rounds", 0)

        if calls:

            if rounds >= MAX_ROUNDS or len(calls) > MAX_BATCH:
                raise ToolLimitError("Tool budget reached")

            ids = [call.get("id") for call in calls]

            if not all(ids) or len(set(ids)) != len(ids):
                raise ValueError("Invalid tool call IDs")

            rounds += 1

        return {
            "messages": [reply],
            "rounds": rounds,
        }

    return agent

# simple routing 
def route(state: AgentState):

    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tools"

    return END

# to return the tool error to the model
def tool_error(error: Exception) -> str:

    if isinstance(error, PermissionError):
        return (
            "Access denied. Use an allowed "
            "workspace-relative path."
        )

    if isinstance(error, FileNotFoundError):
        return (
            "Path missing. List the parent "
            "directory first."
        )

    return (
        "Tool failed. Check arguments and file "
        "type or try another approach."
    )

