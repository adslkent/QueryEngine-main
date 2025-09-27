"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""

import pytest
from query_engine.service_modules.qnode_query import generate_answer
from query_engine.config.queryEngineConfigModel import LLMConfig

# ===============================================================
# Test generate_answer
# ===============================================================
@pytest.mark.asyncio
async def test_generate_answer_with_complex_context(query_engine_config):
    """Test that generate_answer handles complex context with multiple paragraphs."""
    question = "Explain the difference between quantum and classical computing."
    context = """
    Classical computing uses bits as the fundamental unit of information. Each bit can be either 0 or 1.
    
    Quantum computing uses quantum bits or qubits. Due to quantum superposition, qubits can exist in multiple states simultaneously.
    
    Classical computers perform calculations sequentially, while quantum computers can explore multiple solutions in parallel.
    
    Quantum entanglement allows qubits to be correlated in ways that have no classical analog, which can lead to exponential speedup for certain problems.
    """
    answer = await generate_answer(question, context, query_engine_config.drafter_llm_config)

    assert answer
    assert isinstance(answer, str)
    assert len(answer) > 10  # Expect a substantive answer


def test_generate_answer_empty_context(query_engine_config):
    """Test that generate_answer handles empty context gracefully."""
    question = "What is quantum computing?"
    context = ""

    answer = generate_answer(question, context, query_engine_config.drafter_llm_config)

    # Should still return an answer, even with empty context
    assert answer
    assert isinstance(answer, str)
