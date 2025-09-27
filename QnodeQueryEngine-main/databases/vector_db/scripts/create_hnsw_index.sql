-- Create the HNSW index

CREATE INDEX {{index_name}} ON {{table_name}}
USING hnsw ({{column_name}} {{distance_function}})
WITH (m={{m}}, ef_construction={{ef_construction}});