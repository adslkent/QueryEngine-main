"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""

import logging
import pytest
from unittest.mock import MagicMock
from typing import Dict, List

from query_engine.service_modules.qnode_query import get_search_results
from query_engine.data_modeling.typing_hint import Query
from query_engine.config.queryEngineConfigModel import (
    SemanticSearchConfig,
    FulltextSearchConfig,
    HybridSearchConfig,
)

# Test data
MOCK_TABLE = "mock-table"
MOCK_SCHEMA = "mock-schema"


@pytest.fixture
def mock_configs():
    """Create mock configurations with required attributes."""
    # Create mock objects
    # db_config = MagicMock(spec=DatabaseConfig)
    semantic_config = MagicMock(spec=SemanticSearchConfig)
    fulltext_config = MagicMock(spec=FulltextSearchConfig)
    hybrid_config = MagicMock(spec=HybridSearchConfig)

    # Configure hybrid search config
    hybrid_config.fused_top_n = 10
    hybrid_config.max_workers = 4

    # Configure other configs if needed for deeper testing
    # db_config.db_host = "mock-host"
    # db_config.db_name = "mock-db"
    # db_config.db_user = "mock-user"

    # Return all configs as a dictionary
    return {
        "semantic_search_config": semantic_config,
        "fulltext_search_config": fulltext_config,
        "hybrid_search_config": hybrid_config,
    }


@pytest.fixture
def sample_queries() -> List[Query]:
    """Sample queries for testing."""
    return [
        Query(query_text="test query 1", query_id="q1"),
        Query(query_text="test query 2", query_id="q2"),
    ]


@pytest.fixture
def empty_search_results() -> Dict:
    """Mock empty search results."""
    return {"query0": {}, "query1": {}}


@pytest.fixture
def mixed_search_results() -> Dict:
    """Mock mixed empty and non-empty search results."""
    return {
        "query0": {},  # Empty result
        "query1": {  # Non-empty result
            "doc1": {
                "object_id": "obj1",
                "chunk_id": "chunk1",
                "chunk_text": "Sample text for testing",
                "score": 0.95,
            }
        },
    }


class TestGetSearchResults:
    """Test suite for get_search_results function."""

    def test_empty_results_filtering(
        self, mocker, mock_configs, sample_queries, empty_search_results, caplog
    ):
        """Test that empty search results are properly filtered out."""
        # Set up mocking and logging
        mock_hybrid_search = mocker.patch(
            "query_engine.service_module.qnode_query.hybrid_search_in_parallel"
        )
        mock_hybrid_search.return_value = empty_search_results
        caplog.set_level(logging.WARNING)

        # Execute function under test
        results = get_search_results(
            queries=sample_queries,
            table_name=MOCK_TABLE,
            schema_name=MOCK_SCHEMA,
            **mock_configs,
        )

        # Verify results and logs
        assert results == {}
        assert mock_hybrid_search.called
        assert "Qnode Query: Search result for task query0 is empty" in caplog.text
        assert "Qnode Query: Search result for task query1 is empty" in caplog.text

    def test_mixed_results_filtering(
        self, mocker, mock_configs, sample_queries, mixed_search_results, caplog
    ):
        """Test that only empty results are filtered out when results are mixed."""
        # Set up mocking and logging
        mock_hybrid_search = mocker.patch(
            "query_engine.service_modules.qnode_query.hybrid_search_in_parallel"
        )
        mock_hybrid_search.return_value = mixed_search_results
        caplog.set_level(logging.WARNING)

        # Execute function under test
        results = get_search_results(
            queries=sample_queries,
            table_name=MOCK_TABLE,
            schema_name=MOCK_SCHEMA,
            **mock_configs,
        )

        # Verify results and logs
        assert "query0" not in results
        assert "query1" in results
        assert len(results) == 1
        assert "Qnode Query: Search result for task query0 is empty" in caplog.text
        assert "Qnode Query: Search result for task query1 is empty" not in caplog.text

    def test_config_propagation(self, mocker, mock_configs, sample_queries):
        """Test that configurations are correctly passed to the hybrid search function."""
        # Set up mock
        mock_hybrid_search = mocker.patch(
            "query_engine.service_modules.qnode_query.hybrid_search_in_parallel"
        )
        mock_hybrid_search.return_value = {"query0": {"doc1": {"text": "result"}}}

        # Execute function
        get_search_results(
            queries=sample_queries,
            table_name=MOCK_TABLE,
            schema_name=MOCK_SCHEMA,
            **mock_configs,
        )

        # Verify correct args were passed
        mock_hybrid_search.assert_called_once()
        call_kwargs = mock_hybrid_search.call_args[1]

        assert call_kwargs["queries"] == sample_queries
        assert call_kwargs["db_config"] == mock_configs["db_config"]
        assert (
            call_kwargs["semantic_search_config"]
            == mock_configs["semantic_search_config"]
        )
        assert (
            call_kwargs["fulltext_search_config"]
            == mock_configs["fulltext_search_config"]
        )
        assert (
            call_kwargs["fused_top_n"]
            == mock_configs["hybrid_search_config"].fused_top_n
        )
        assert (
            call_kwargs["max_workers"]
            == mock_configs["hybrid_search_config"].max_workers
        )
