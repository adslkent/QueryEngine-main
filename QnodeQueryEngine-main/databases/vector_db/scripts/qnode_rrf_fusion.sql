-- RRF Fusion Query

WITH semantic_search AS (
    {{semantic_query_sql}}
),
fulltext_search AS (
    {{fulltext_query_sql}}
)
SELECT
    COALESCE(semantic_search.object_id, fulltext_search.object_id) AS object_id,
    COALESCE(semantic_search.chunk_id, fulltext_search.chunk_id) AS chunk_id,
    COALESCE(semantic_search.chunk_text, fulltext_search.chunk_text) AS chunk_text,
    -- Calculate RRF score (example)
    (
        COALESCE(1.0/(%(k)s + semantic_search.rank), 0) + 
        COALESCE(1.0/(%(k)s + fulltext_search.rank), 0)
    )::float AS rrf_score
FROM semantic_search
FULL OUTER JOIN fulltext_search ON semantic_search.object_id = fulltext_search.object_id AND
                                    semantic_search.chunk_id = fulltext_search.chunk_id
ORDER BY rrf_score DESC
LIMIT %(fused_top_n)s;