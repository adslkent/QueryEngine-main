"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""

from typing import List, Generator, Literal
from databases.vector_db.pgvector_db import PGVectorDB
from query_engine.helper.task_manager import TaskManager
from query_engine.data_modeling.typing_hint import (
    Query,
    ParallelSearchResult,
    FusedResult,
)
from query_engine.config.queryEngineConfigModel import (
    SemanticSearchConfig,
    FulltextSearchConfig,
    HybridSearchConfig,
    RRFusionConfig,
    FusionConfig,
)


def hybrid_search(
    query_vector: List[float],
    keywords: List[str],
    schema_name: str,
    table_name: str,
    semantic_search_config: SemanticSearchConfig,
    fulltext_search_config: FulltextSearchConfig,
    hybrid_search_config: HybridSearchConfig,
    rrfusion_config: RRFusionConfig,
    query_top_n: int = 50,
    fused_top_n: int = 20,
    fuse_for: Literal["qnode", "qbrain"] = "qnode",
    db: PGVectorDB = None
) -> List[FusedResult]:
    """
    Perform a hybrid search (semantic + fulltext) on the vector database,
    returning a list of fused results.

    Args:
        query_vector: The query vector to search for.
        keywords: The keywords to search for.
        db_config: The database configuration defined in the query engine config file.
        semantic_search_config: The semantic search configuration defined in the query engine config file.
        fulltext_search_config: The fulltext search configuration defined in the query engine config file.
        hybrid_search_config: The hybrid search configuration defined in the query engine config file.
        query_top_n: The number of results to return from the semantic search.
        fused_top_n: The number of results to return from the fusion.

    Returns:
        A list of fused results. For example:
        [
            (1, 1, "Chunk 1", 0.95),
            (2, 2, "Chunk 2", 0.90),
            ...
        ]
    """
    use_provided_db = db is not None
    if not use_provided_db:
        db = PGVectorDB(min_size=1, max_size=10)
    
    try:
        fused_results = db.rrf(
            display_fields=hybrid_search_config.display_fields,
            query_top_n=query_top_n,
            fused_top_n=fused_top_n,
            similarity_threshold=semantic_search_config.similarity_threshold,
            k=rrfusion_config.k,
            query_vector=query_vector,
            keywords=keywords,
            fulltext_target_fields=fulltext_search_config.target_fields,
            schema_name=schema_name,
            table_name=table_name,
            fuse_for=fuse_for,
        )
        print("Length of fused results: ", len(fused_results))
        return fused_results
    finally:
        # Only close if we created the connection
        if not use_provided_db and db:
            db.close()


def hybrid_search_in_parallel(
    queries: List[Query] | Generator[Query, None, None],
    schema_name: str,
    table_name: str,
    semantic_search_config: SemanticSearchConfig,
    fulltext_search_config: FulltextSearchConfig,
    hybrid_search_config: HybridSearchConfig,
    rrfusion_config: RRFusionConfig,
    fusion_config: FusionConfig,
    max_workers: int,
    fuse_for: Literal["qnode", "qbrain"] = "qnode",
    db_pool: PGVectorDB = None
) -> ParallelSearchResult:
    """
    Perform a hybrid search in parallel.
    """
    search_args = [
        (
            "query" + str(i),
            hybrid_search.__name__,
            {
                "query_vector": query["sub_query"],
                "keywords": query["entities"],
                "schema_name": schema_name,
                "table_name": table_name,
                "semantic_search_config": semantic_search_config,
                "fulltext_search_config": fulltext_search_config,
                "hybrid_search_config": hybrid_search_config,
                "rrfusion_config": rrfusion_config,
                "query_top_n": fusion_config.query_top_n,
                "fused_top_n": fusion_config.fused_top_n,
                "fuse_for": fuse_for,
                "db": db_pool
            },
        )
        for i, query in enumerate(queries)
    ]

    hybrid_search_manager = TaskManager((hybrid_search,), max_workers=max_workers)
    fused_results = hybrid_search_manager.execute(search_args, executor_type="thread")
    return fused_results
