import pytest


@pytest.fixture
def fulltext_keywords():
    return ["Microsoft Quantum Development Kit", "Quantum Development"]


@pytest.fixture
def semantic_query():
    return "What is the Microsoft Quantum Development Kit, and what is its primary purpose?"
