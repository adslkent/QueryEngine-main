SELECT indexname 
FROM pg_indexes 
WHERE indexname = %(index_name)s
AND tablename = %(table_name)s
AND schemaname = %(schema_name)s;