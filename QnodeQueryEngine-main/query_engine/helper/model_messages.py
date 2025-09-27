
from typing import List
from query_engine.data_modeling.typing_hint import FormattedMessage


def format_message(
    messages: List[FormattedMessage], **kwargs
) -> List[FormattedMessage]:
    """
    Format a list of messages with a dictionary of kwargs defined in the OpenAI model.

    Args:
        messages: A list of messages to format with the role in the first element and the content in the second element.
        **kwargs: A dictionary of kwargs to format the messages with.

    Returns:
        A list of formatted messages.

    Example:
        messages = [
            ("user", "Hello, {name}!"),
            ("assistant", "Hello, {name}!")
        ]
        kwargs = {"name": "John"}
        formatted_messages = format_message(messages, **kwargs)
    """
    formatted_messages = []

    for role, content in messages:
        msg = {
            "role": role,
            "content": content.format(**kwargs)
            if any(f"{{{p}}}" in content for p in kwargs)
            else content,
        }
        formatted_messages.append(msg)
    return formatted_messages