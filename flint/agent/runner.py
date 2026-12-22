from uuid import uuid4

from langchain_core.messages import HumanMessage
from langgraph.errors import GraphRecursionError

from rich.text import Text

from flint.agent.nodes import ToolLimitError
from flint.agent.state import MAX_ROUNDS

def safe(text: str) -> str:

    return "".join(
        c if c.isprintable() or c in "\n\t" else " "
        for c in text
    )

def run_turn(graph, history, question, console):

    thread = uuid4().hex # unique thread id

    config = {
        "configurable": {
            "thread_id": thread
        },
        "recursion_limit": 2 * MAX_ROUNDS + 4,
        "max_concurrency": 3,
    }

    # appending the new message
    messages = history.get_messages()

    messages.append(
        HumanMessage(content=question)
    )

    answer = None

    try:

        for mode, event in graph.stream(
            {
                "messages": messages,
                "rounds": 0,
            },
            config=config,
            stream_mode=["custom", "updates"],
        ):

            if mode == "custom":

                _, text = event

                console.print(
                    Text(safe(text)),
                    end="",
                    soft_wrap=True,
                )

            elif "agent" in event:

                reply = event["agent"]["messages"][-1]

                if reply.tool_calls:

                    for call in reply.tool_calls:

                        path = str(
                            call["args"].get("path", ".")
                        )[:100]

                        label = safe(
                            f"{call['name']}  {path}"
                        )

                        console.print(
                            Text(
                                "\n→ " + label,
                                style="cyan"
                            )
                        )

                else:
                    answer = str(reply.text)

            elif "tools" in event:

                for result in event["tools"]["messages"]:

                    preview = str(
                        result.content
                    )[:240].splitlines()[:3]

                    console.print(
                        Text(
                            safe("\n".join(preview)),
                            style="dim",
                        )
                    )

        if not answer:
            raise ValueError("No final answer")

        console.print()

        history.add_user_message(question)
        history.add_ai_message(answer)

    except (ToolLimitError, GraphRecursionError):

        console.print(
            "\nTool limit reached. Try a narrower question.",
            style="yellow",
        )

    except Exception as error:

        console.print(
            f"\nTurn failed ({type(error).__name__}). "
            "Check model and tool support.",
            style="red",
            markup=False,
        )

    finally:

        graph.checkpointer.delete_thread(thread)
