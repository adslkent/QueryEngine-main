"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import pytest
from query_engine.service_modules.qnode_query import get_search_results


def test_get_search_results_basic_functionality(
    sample_queries,
    table_name,
    schema_name,
    query_engine_config
):
    """Test basic functionality of the get_search_results function."""
    # pgvectordb = await anext(pgvectordb)
    results = get_search_results(
        queries=sample_queries,
        table_name=table_name,
        schema_name=schema_name,
        semantic_search_config=query_engine_config.semantic_search_config,
        fulltext_search_config=query_engine_config.fulltext_search_config,
        hybrid_search_config=query_engine_config.hybrid_search_config,
        rrfusion_config=query_engine_config.rrfusion_config,
        fusion_config=query_engine_config.fusion_config,
        llm_embedding_config=query_engine_config.llm_embedding_config
    )
    # Basic validation of results
    assert isinstance(results, dict)
    # Each result should match the expected structure

    for result in results:
        assert isinstance(result, tuple)
        assert isinstance(results[result], str)
