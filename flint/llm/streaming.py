from collections.abc import Iterator

from langchain_core.messages import BaseMessage
from langchain_core.language_models.chat_models import BaseChatModel


def stream_response(
    model: BaseChatModel,
    messages: list[BaseMessage],
) -> Iterator[str]:

    for chunk in model.stream(messages):
        if chunk.text:
            yield chunk.text