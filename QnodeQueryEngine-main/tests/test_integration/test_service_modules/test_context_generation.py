"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""

import pytest
from query_engine.service_modules.qnode_query import generate_context
from query_engine.data_modeling.typing_hint import SearchedChunk
from dataclasses import dataclass
from typing import List


# ===============================================================
# Test generate_context
# ===============================================================
def test_generate_context_basic():
    """Test that generate_context correctly generates a context string from chunks."""
    # Create sample SearchedChunk objects
    chunks = [
        SearchedChunk("doc1", "chunk1", "This is the first chunk of information."),
        SearchedChunk("doc1", "chunk2", "This is the second chunk with more details."),
        SearchedChunk("doc2", "chunk1", "This chunk comes from a different document."),
        SearchedChunk("doc2", "chunk2", "This is the final chunk of our test data."),
    ]

    # Define a group of indexes - first group with chunks at index 0 and 1
    idx_group = [0, 1]

    # Generate context
    context = generate_context(idx_group, chunks)

    # Expected context should contain chunks 0 and 1
    expected_context = (
        "This is the first chunk of information.\n"
        "This is the second chunk with more details.\n"
    )
    assert context == expected_context

    # Test another group - second group with chunks at index 2 and 3
    idx_group = [2, 3]
    context = generate_context(idx_group, chunks)

    # Expected context should contain chunks 2 and 3
    expected_context = (
        "This chunk comes from a different document.\n"
        "This is the final chunk of our test data.\n"
    )
    assert context == expected_context


def test_generate_context_single_chunk():
    """Test generate_context with a single chunk."""
    chunks = [
        SearchedChunk("doc1", "chunk1", "This is a sample chunk."),
        SearchedChunk("doc2", "chunk1", "This is another chunk."),
    ]

    # Single chunk group
    idx_group = [0]

    # Generate context
    context = generate_context(idx_group, chunks)

    # Should contain only chunk 0
    assert context == "This is a sample chunk.\n"


def test_generate_context_empty_chunks():
    """Test generate_context with an empty chunks list."""
    chunks = []
    idx_group = [0, 1]

    # This should raise an IndexError because we're trying to access chunks that don't exist
    with pytest.raises(IndexError):
        generate_context(idx_group, chunks)


def test_generate_context_multiple_chunks():
    """Test that generate_context correctly concatenates multiple chunks."""
    chunks = [
        SearchedChunk("doc1", "chunk1", "Introduction to quantum computing."),
        SearchedChunk(
            "doc1", "chunk2", "Quantum bits or qubits can exist in multiple states."
        ),
        SearchedChunk("doc2", "chunk1", "Classical computing uses binary bits."),
        SearchedChunk(
            "doc3", "chunk1", "Applications of quantum computing include cryptography."
        ),
        SearchedChunk(
            "doc3",
            "chunk2",
            "Quantum supremacy refers to quantum computers outperforming classical ones.",
        ),
    ]

    # A group with different numbers of chunks
    idx_group = [1, 2, 3]

    # Generate context
    context = generate_context(idx_group, chunks)

    # Expected context
    expected_context = (
        "Quantum bits or qubits can exist in multiple states.\n"
        "Classical computing uses binary bits.\n"
        "Applications of quantum computing include cryptography.\n"
    )
    assert context == expected_context


def test_generate_context_with_non_sequential_indexes():
    """Test that generate_context handles non-sequential indexes correctly."""
    chunks = [
        SearchedChunk(
            "doc1",
            "chunk1",
            "The first principle of quantum mechanics is superposition.",
        ),
        SearchedChunk(
            "doc2", "chunk1", "Entanglement is another key quantum phenomenon."
        ),
        SearchedChunk(
            "doc3",
            "chunk1",
            "Quantum decoherence is a major challenge in quantum computing.",
        ),
    ]

    # Non-sequential indexes
    idx_group = [0, 2]

    # Generate context
    context = generate_context(idx_group, chunks)

    # Expected context should contain chunks 0 and 2
    expected_context = (
        "The first principle of quantum mechanics is superposition.\n"
        "Quantum decoherence is a major challenge in quantum computing.\n"
    )
    assert context == expected_context
