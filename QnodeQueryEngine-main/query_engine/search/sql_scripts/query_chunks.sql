-- Query chunk texts based on object ids and chunk ids.

SELECT c.object_id, c.chunk_id, c.chunk_text
FROM {{table_name}} c
JOIN (
    SELECT unnest(%s)::bigint as object_id, unnest(%s)::bigint as chunk_id
) as t ON c.object_id = t.object_id AND c.chunk_id = t.chunk_id