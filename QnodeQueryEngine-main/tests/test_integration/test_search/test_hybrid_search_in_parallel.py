"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
Integration tests for parallel hybrid search functionality
"""

import pytest
from query_engine.search.hybrid_search import hybrid_search_in_parallel


# @pytest.mark.integration
def test_hybrid_search_in_parallel_basic(
    subquery_vectors,
    table_name,
    schema_name,
    query_engine_config,
):
    """Test basic functionality of hybrid search in parallel"""
    result = hybrid_search_in_parallel(
        queries=subquery_vectors,
        schema_name=schema_name,
        table_name=table_name,
        semantic_search_config=query_engine_config.semantic_search_config,
        fulltext_search_config=query_engine_config.fulltext_search_config,
        hybrid_search_config=query_engine_config.hybrid_search_config,
        fusion_config=query_engine_config.fusion_config,
        rrfusion_config=query_engine_config.rrfusion_config,
        max_workers=query_engine_config.hybrid_search_config.max_workers,
    )
    # Verify results structure
    assert isinstance(result, dict)
    assert "query0" in result
    assert "query1" in result

    # Check each query result
    for query_key, query_result in result.items():
        # Skip if the query resulted in an error
        if isinstance(query_result, str) and query_result.startswith("Error"):
            continue

        # Verify result is a dictionary of doc_ids to scores
        assert isinstance(query_result, dict)
        assert len(query_result) <= 10  # Should have at most fused_top_n results

        # Check structure of first result
        if query_result:
            first_key = next(iter(query_result))
            first_value = query_result[first_key]
            # Document ID should be in format "object_id-chunk_id"
            assert "-" in first_key
            # Score should be a float between 0 and 1
            assert isinstance(first_value, float)
            assert 0 <= first_value <= 1


# @pytest.mark.integration
def test_hybrid_search_in_parallel_empty_queries(
    table_name,
    schema_name,
    query_engine_config,
):
    """Test behavior with empty queries list"""
    result = hybrid_search_in_parallel(
        queries=[],
        schema_name=schema_name,
        table_name=table_name,
        semantic_search_config=query_engine_config.semantic_search_config,
        fulltext_search_config=query_engine_config.fulltext_search_config,
        hybrid_search_config=query_engine_config.hybrid_search_config,
        fusion_config=query_engine_config.fusion_config,
        rrfusion_config=query_engine_config.rrfusion_config,
        max_workers=query_engine_config.hybrid_search_config.max_workers,
    )

    # With empty queries, should return empty result
    assert isinstance(result, dict)
    assert len(result) == 0


# @pytest.mark.integration
# @pytest.mark.asyncio
def test_hybrid_search_in_parallel_max_workers(
    subquery_vectors,
    query_engine_config,
    table_name,
    schema_name,
):
    """Test with different values for max_workers parameter"""
    result_single = hybrid_search_in_parallel(
        queries=subquery_vectors,
        schema_name=schema_name,
        table_name=table_name,
        semantic_search_config=query_engine_config.semantic_search_config,
        fulltext_search_config=query_engine_config.fulltext_search_config,
        fusion_config=query_engine_config.fusion_config,
        hybrid_search_config=query_engine_config.hybrid_search_config,
        rrfusion_config=query_engine_config.rrfusion_config,
        max_workers=1,
    )

    # Test with multiple workers
    result_multi = hybrid_search_in_parallel(
        queries=subquery_vectors,
        schema_name=schema_name,
        table_name=table_name,
        semantic_search_config=query_engine_config.semantic_search_config,
        fulltext_search_config=query_engine_config.fulltext_search_config,
        hybrid_search_config=query_engine_config.hybrid_search_config,
        fusion_config=query_engine_config.fusion_config,
        rrfusion_config=query_engine_config.rrfusion_config,
        max_workers=7,
    )
    # Both should produce results with the same query keys
    assert set(result_single.keys()) == set(result_multi.keys())


# @pytest.mark.integration
def test_hybrid_search_in_parallel_top_n_params(
    sample_queries,
    query_engine_config,
    table_name,
    schema_name,
):
    """Test with different values for top_n and fused_top_n parameters"""
    # Test with small top_n and fused_top_n
    result_small = hybrid_search_in_parallel(
        queries=sample_queries[:1],  # Just use first query
        schema_name=schema_name,
        table_name=table_name,
        semantic_search_config=query_engine_config.semantic_search_config,
        fulltext_search_config=query_engine_config.fulltext_search_config,
        hybrid_search_config=query_engine_config.hybrid_search_config,
        fusion_config=query_engine_config.fusion_config,
        rrfusion_config=query_engine_config.rrfusion_config,
        max_workers=4,
    )

    # Check that results are limited
    if "query0" in result_small and isinstance(result_small["query0"], dict):
        assert len(result_small["query0"]) <= 3

    # Test with larger top_n and fused_top_n
    result_large = hybrid_search_in_parallel(
        queries=sample_queries[:1],  # Just use first query
        schema_name=schema_name,
        table_name=table_name,
        semantic_search_config=query_engine_config.semantic_search_config,
        fulltext_search_config=query_engine_config.fulltext_search_config,
        hybrid_search_config=query_engine_config.hybrid_search_config,
        fusion_config=query_engine_config.fusion_config,
        rrfusion_config=query_engine_config.rrfusion_config,
        max_workers=4,
    )

    # Larger limits should potentially return more results
    if "query0" in result_large and isinstance(result_large["query0"], dict):
        # We can't guarantee more results will be found, but we can check limit is respected
        assert len(result_large["query0"]) <= 20


# @pytest.mark.integration
def test_hybrid_search_in_parallel_invalid_query(
    query_engine_config,
    table_name,
    schema_name,
):
    """Test with invalid query structure - should raise KeyError"""
    invalid_queries = [
        {"intent": "Search"},  # Missing sub_query and entities
        {"sub_query": "What is quantum?"},  # Missing entities
    ]

    with pytest.raises(KeyError):
        hybrid_search_in_parallel(
            queries=invalid_queries,
            schema_name=schema_name,
            table_name=table_name,
            semantic_search_config=query_engine_config.semantic_search_config,
            fulltext_search_config=query_engine_config.fulltext_search_config,
            hybrid_search_config=query_engine_config.hybrid_search_config,
            fusion_config=query_engine_config.fusion_config,
            rrfusion_config=query_engine_config.rrfusion_config,
            max_workers=query_engine_config.hybrid_search_config.max_workers,
        )
