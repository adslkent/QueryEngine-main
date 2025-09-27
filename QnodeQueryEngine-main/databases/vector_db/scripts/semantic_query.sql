-- Semantic Query using cosine similarity

SELECT 
    {{display_fields}},
    1 - (embedding <=> %(query_vector)s::vector) AS similarity_score,
    RANK () OVER (ORDER BY embedding <=> %(query_vector)s::vector) AS rank
FROM {{schema_table}}
WHERE 1 - (embedding <=> %(query_vector)s::vector) > %(similarity_threshold)s
ORDER BY similarity_score
DESC LIMIT %(top_n)s