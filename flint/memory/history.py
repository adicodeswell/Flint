from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    AIMessage,
    SystemMessage,
)


class ConversationHistory:

    def __init__(self, system_prompt: str):
        self._system_prompt = system_prompt

        self._messages: list[BaseMessage] = [
            SystemMessage(content=system_prompt)
        ]

    def add_user_message(self, message: str) -> None:
        self._messages.append(
            HumanMessage(content=message)
        )

    def add_ai_message(self, message: str) -> None:
        self._messages.append(
            AIMessage(content=message)
        )
        

    def get_messages(self) -> list[BaseMessage]:
        return self._messages.copy()

    def clear(self) -> None:
        self._messages = [
            SystemMessage(content=self._system_prompt)
        ]