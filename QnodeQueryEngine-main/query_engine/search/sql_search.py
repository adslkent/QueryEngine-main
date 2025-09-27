"""
Qiri.ai. Copyright (c) 2024. All rights reserved.

Normal queries to databases.
"""

from typing import List, Tuple
from databases.vector_db.pgvector_db import PGVectorDB
from query_engine.search.sql_scripts import load_sql

ObjectId = int
ChunkId = int
ChunkText = str
ObjectNameLink = str
ObjectContent = str
Topic = str
Classification = str
ChunkResult = Tuple[ObjectId, ChunkId, ChunkText]
MetadataResult = Tuple[ObjectId, ObjectNameLink, ObjectContent, Topic, Classification]

def query_metadata(
    obj_ids: List[str], db: PGVectorDB, schema_name: str = None, table_name: str = None
) -> List[MetadataResult]:
    """
    Query metadata based on object ids.

    Args:
        obj_ids: List of object ids. For example: ["1", "2", "3"]
        db: Database connection
        schema_name: Optional schema name (defaults to db.schema_name)
        table_name: Optional table name (defaults to db.table_name)
    """
    if not obj_ids:
        raise ValueError("Query_Metadata: No object ids provided.")

    query_metadata_sql = load_sql(
        "query_metadata", table_name=f'"{schema_name}".{table_name}'
    )

    results = db.execute(query_metadata_sql, (obj_ids,), fetch=True)
    return results
