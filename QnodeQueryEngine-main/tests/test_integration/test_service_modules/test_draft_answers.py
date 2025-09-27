"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""

import pytest
from query_engine.data_modeling.typing_hint import SearchedChunk
from query_engine.service_modules.qnode_query import generate_draft_answers

# ===============================================================
# Test generate_draft_answers
# ===============================================================
# @pytest.mark.asyncio
def test_generate_draft_answers_basic(query_engine_config):
    """Test that generate_draft_answers returns a dictionary of answers with indexed keys."""
    # Simple user prompt
    user_prompt = "What is quantum computing?"

    # Create sample ChunkResult objects (tuples with object_id, chunk_id, chunk_text)
    chunks = [
        (
            "doc1",
            "chunk1",
            "Quantum computing is a type of computation that harnesses quantum mechanics.",
        ),
        (
            "doc1",
            "chunk2",
            "Qubits can exist in multiple states simultaneously due to superposition.",
        ),
        ("doc2", "chunk1", "Classical computing uses bits which can only be 0 or 1."),
        (
            "doc2",
            "chunk2",
            "Quantum computers are expected to solve certain problems much faster than classical computers.",
        ),
    ]
    reranked_chunks = [
        SearchedChunk(object_id=obj_id, chunk_id=chunk_id, text=chunk_text)
        for obj_id, chunk_id, chunk_text in chunks
    ]

    # Define grouped indexes - two groups with 2 chunks each
    grouped_indexes = [
        (0, 1),  # First group: chunks about quantum computing
        (2, 3),  # Second group: chunks comparing classical and quantum
    ]
    import time

    start_time = time.time()
    # Generate draft answers
    results = generate_draft_answers(
        user_prompt=user_prompt,
        grouped_indexes=grouped_indexes,
        reranked_chunks=reranked_chunks,
        llm_config=query_engine_config.drafter_llm_config,
        max_workers=7,
    )
    end_time = time.time()
    print(f"Time taken to generate draft answers: {end_time - start_time:.2f} seconds")
    # print("RESULTS", results)
    # assert False
    # Verify that the result is a dictionary
    assert isinstance(results, dict)
    assert len(results) == 2

    # Keys should be string positions ("0", "1")
    assert "(0, 1)" in results
    assert "(2, 3)" in results

    # Each answer should be a dictionary with two attributions "rationale" and "response"
    for answer in results.values():
        assert isinstance(answer, dict)
        assert "rationale" in answer
        assert len(answer) == 2  # Reasonable answers should be longer than this

    # The first answer should contain quantum computing keywords
    assert any(
        keyword in results["(0, 1)"].lower()
        for keyword in ["quantum", "qubits", "superposition", "computation"]
    )

    # The second answer should contain comparative keywords
    assert any(
        keyword in results["(2, 3)"].lower()
        for keyword in ["classical", "bits", "faster"]
    )


@pytest.mark.asyncio
async def test_generate_draft_answers_single_group(query_engine_config):
    """Test generate_draft_answers with a single group."""
    # Specific question
    user_prompt = "What are quantum gates?"

    # Single group of chunks about quantum gates
    chunks = [
        (
            "doc1",
            "chunk1",
            "Quantum gates are the building blocks of quantum circuits.",
        ),
        (
            "doc1",
            "chunk2",
            "Common quantum gates include the Hadamard gate, the CNOT gate, and the Pauli gates.",
        ),
    ]

    # One group with both chunks
    grouped_indexes = [
        (0, 1),
    ]
    
    reranked_chunks = [
        SearchedChunk(object_id=obj_id, chunk_id=chunk_id, text=chunk_text)
        for obj_id, chunk_id, chunk_text in chunks
    ]

    # Generate draft answers
    results = generate_draft_answers(
        user_prompt=user_prompt,
        grouped_indexes=grouped_indexes,
        reranked_chunks=reranked_chunks,
        llm_config=query_engine_config.drafter_llm_config,
    )
    # Verify we get one result
    assert isinstance(results, dict)
    assert len(results) == 1
    assert "(0, 1)" in results

    # The answer should mention quantum gates
    assert isinstance(results["(0, 1)"], str)
    assert any(
        term in results["(0, 1)"].lower()
        for term in ["gate", "circuit", "hadamard", "cnot", "pauli", "building blocks"]
    )


def test_generate_draft_answers_empty_groups(query_engine_config):
    """Test generate_draft_answers with empty group list."""
    # Question
    user_prompt = "What is a quantum algorithm?"

    # Chunks (not used in this test)
    chunks = [
        (
            "doc1",
            "chunk1",
            "Quantum algorithms are designed to run on quantum computers.",
        ),
    ]

    # Empty list of groups
    grouped_indexes = []

    # Generate draft answers
    results = generate_draft_answers(
        user_prompt=user_prompt,
        grouped_indexes=grouped_indexes,
        reranked_chunks=[
            SearchedChunk(object_id=obj_id, chunk_id=chunk_id, text=chunk_text)
            for obj_id, chunk_id, chunk_text in chunks
        ],
        llm_config=query_engine_config.drafter_llm_config,
    )

    # Should return an empty dictionary
    assert isinstance(results, dict)
    assert len(results) == 0
