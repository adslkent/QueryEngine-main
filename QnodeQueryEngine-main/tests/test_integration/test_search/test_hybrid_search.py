import pytest
from query_engine.search.hybrid_search import hybrid_search


@pytest.mark.asyncio
async def test_hybrid_search(
    query_vectors,
    fulltext_keywords,
    query_engine_config,
    schema_name,
    table_name,
    pgvectordb
):
    # pgvectordb = await anext(pgvectordb)
    results = await hybrid_search(
        query_vector=query_vectors[0],
        keywords=fulltext_keywords,
        schema_name=schema_name,
        table_name=table_name,
        db=pgvectordb,
        semantic_search_config=query_engine_config.semantic_search_config,
        fulltext_search_config=query_engine_config.fulltext_search_config,
        hybrid_search_config=query_engine_config.hybrid_search_config,
        rrfusion_config=query_engine_config.rrfusion_config,
        query_top_n=50,
        fused_top_n=10,
    )

    assert len(results) == 20
    assert isinstance(results, list)
