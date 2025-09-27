-- Keyword Query using cosine similarity

SELECT 
    {{display_fields}},
    ts_rank_cd(to_tsvector('english', {{target_fields}}), keywords) AS score,
    RANK () OVER (ORDER BY ts_rank_cd(to_tsvector('english', {{target_fields}}), keywords) DESC) AS rank
FROM {{table_name}}, to_tsquery('english', %(keywords)s) keywords
WHERE to_tsvector('english', {{target_fields}}) @@ keywords
{% if fuse_for == 'qbrain' %}AND (content_type ~ 'chunk' OR content_type ~ 'level'){% endif %}
ORDER BY ts_rank_cd(to_tsvector('english', {{target_fields}}), keywords)
DESC LIMIT %(top_n)s