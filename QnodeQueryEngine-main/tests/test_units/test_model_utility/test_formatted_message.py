import pytest
from query_engine.helper.model_messages import format_message


def test_basic_message_formatting():
    """Test basic message formatting with a single placeholder."""
    messages = [("user", "Hello, {name}!")]
    kwargs = {"name": "John"}

    result = format_message(messages, **kwargs)

    assert result == [{"role": "user", "content": "Hello, John!"}]


def test_multiple_messages_same_placeholder():
    """Test formatting multiple messages with the same placeholder."""
    messages = [
        ("user", "Hello, {name}!"),
        ("assistant", "Hi {name}, how can I help you today?"),
    ]
    kwargs = {"name": "Alice"}

    result = format_message(messages, **kwargs)

    expected = [
        {"role": "user", "content": "Hello, Alice!"},
        {"role": "assistant", "content": "Hi Alice, how can I help you today?"},
    ]
    assert result == expected


def test_multiple_different_placeholders():
    """Test formatting messages with different placeholders."""
    messages = [
        ("user", "My name is {name} and I am {age} years old."),
        ("assistant", "Nice to meet you, {name}!"),
    ]
    kwargs = {"name": "Bob", "age": "30"}

    result = format_message(messages, **kwargs)

    expected = [
        {"role": "user", "content": "My name is Bob and I am 30 years old."},
        {"role": "assistant", "content": "Nice to meet you, Bob!"},
    ]
    assert result == expected


def test_no_placeholders():
    """Test messages with no placeholders."""
    messages = [("user", "Hello!"), ("assistant", "Hi there!")]
    kwargs = {"name": "Charlie"}

    result = format_message(messages, **kwargs)

    expected = [
        {"role": "user", "content": "Hello!"},
        {"role": "assistant", "content": "Hi there!"},
    ]
    assert result == expected


def test_mixed_placeholders():
    """Test a mix of messages with and without placeholders."""
    messages = [
        ("user", "Hello, I'm {name}."),
        ("assistant", "Hi there!"),
        ("user", "I'm {age} years old."),
        ("assistant", "Nice to meet you, {name}!"),
    ]
    kwargs = {"name": "Dave", "age": "25"}

    result = format_message(messages, **kwargs)

    expected = [
        {"role": "user", "content": "Hello, I'm Dave."},
        {"role": "assistant", "content": "Hi there!"},
        {"role": "user", "content": "I'm 25 years old."},
        {"role": "assistant", "content": "Nice to meet you, Dave!"},
    ]
    assert result == expected


def test_empty_messages_list():
    """Test with an empty messages list."""
    messages = []
    kwargs = {"name": "Eve"}

    result = format_message(messages, **kwargs)

    assert result == []


def test_multiple_placeholders_in_message():
    """Test message with multiple placeholders."""
    messages = [("user", "My name is {name}, I am {age} years old and I like {hobby}.")]
    kwargs = {"name": "Frank", "age": "40", "hobby": "reading"}

    result = format_message(messages, **kwargs)

    expected = [
        {
            "role": "user",
            "content": "My name is Frank, I am 40 years old and I like reading.",
        }
    ]
    assert result == expected


def test_special_characters_in_placeholders():
    """Test handling of special characters in placeholder values."""
    messages = [("user", "My query is: {query}")]
    kwargs = {"query": "SELECT * FROM users WHERE name='John';"}

    result = format_message(messages, **kwargs)

    expected = [
        {
            "role": "user",
            "content": "My query is: SELECT * FROM users WHERE name='John';",
        }
    ]
    assert result == expected


def test_no_kwargs_provided():
    """Test when no kwargs are provided."""
    messages = [("user", "Hello, {name}!"), ("assistant", "Hi there!")]

    result = format_message(messages)

    # Should keep the placeholder as is since no kwargs are provided
    expected = [
        {"role": "user", "content": "Hello, {name}!"},
        {"role": "assistant", "content": "Hi there!"},
    ]
    assert result == expected


def test_empty_content():
    """Test with empty content string."""
    messages = [("user", ""), ("assistant", "{response}")]
    kwargs = {"response": "I don't understand."}

    result = format_message(messages, **kwargs)

    expected = [
        {"role": "user", "content": ""},
        {"role": "assistant", "content": "I don't understand."},
    ]
    assert result == expected
