-- Query metadata based on object ids.

SELECT m.object_id, m.object_name_link, m.object_content, m.topic, m.classification
FROM {{table_name}} m
WHERE m.object_id = ANY(ARRAY[%s]::bigint[])