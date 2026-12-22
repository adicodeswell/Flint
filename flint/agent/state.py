from typing import NotRequired

from langgraph.graph import MessagesState


class AgentState(MessagesState):
    rounds: NotRequired[int]


MAX_ROUNDS = 16
MAX_BATCH = 7