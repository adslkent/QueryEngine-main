-- RRF Fusion Query

WITH semantic_search AS (
    {{semantic_query_sql}}
),
fulltext_search AS (
    {{fulltext_query_sql}}
)
SELECT
    COALESCE(semantic_search.document_id, fulltext_search.document_id) AS document_id,
    COALESCE(semantic_search.content, fulltext_search.content) AS content,
    COALESCE(semantic_search.filename, fulltext_search.filename) AS filename,
    COALESCE(semantic_search.original_file, fulltext_search.original_file) AS source_path,
    -- Calculate RRF score (example)
    (
        COALESCE(1.0/(%(k)s + semantic_search.rank), 0) + 
        COALESCE(1.0/(%(k)s + fulltext_search.rank), 0)
    )::float AS rrf_score
FROM semantic_search
FULL OUTER JOIN fulltext_search ON semantic_search.document_id = fulltext_search.document_id
ORDER BY rrf_score DESC
LIMIT %(fused_top_n)s;