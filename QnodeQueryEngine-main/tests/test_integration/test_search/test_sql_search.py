"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""

import pytest
from query_engine.search.sql_search import query_metadata
from query_engine.data_modeling.typing_hint import SearchResult


# ================================================================================
# Test query_metadata
# ================================================================================


@pytest.fixture
def schema_name():
    return "qNode_Quantum_Computing"


@pytest.fixture
def table_name():
    return "qnode_context_metadata"


def test_query_metadata_basic(pgvector_db, schema_name, table_name):
    """Test that query_metadata returns results for valid object IDs."""
    # Sample object IDs (modify these to match your test database)
    obj_ids = [24, 1, 3]

    # Execute the function
    results = query_metadata(
        obj_ids=obj_ids, db=pgvector_db, schema_name=schema_name, table_name=table_name
    )

    # Basic assertions
    assert results is not None
    assert isinstance(results, list)
    assert len(results) > 0

    # Each result should have 5 fields: object_id, object_name_link, object_content, topic, classification
    assert len(results[0]) == 5


def test_query_metadata_result_structure(pgvector_db, schema_name, table_name):
    """Test that the result structure from query_metadata matches expectations."""
    # Take just one object ID to simplify test
    obj_id = 24

    results = query_metadata(
        obj_ids=[obj_id], db=pgvector_db, schema_name=schema_name, table_name=table_name
    )

    # Skip test if no results (ID might not exist in test DB)
    if not results:
        pytest.skip(
            f"No results found for object ID {obj_id} - skipping structure test"
        )

    # Check result structure
    object_id, object_name_link, object_content, topic, classification = results[0]

    # Verify data types
    assert isinstance(object_id, int)
    assert isinstance(object_name_link, str)
    assert isinstance(object_content, str)
    assert isinstance(topic, str) or topic is None
    assert isinstance(classification, str) or classification is None

    # Verify values
    assert object_id == obj_id  # Object ID should match the requested ID


def test_query_metadata_multiple_ids(pgvector_db, schema_name, table_name):
    """Test query_metadata with multiple object IDs."""
    # Sample object IDs (modify these to match your test database)
    obj_ids = [24, 1, 3]

    results = query_metadata(
        obj_ids=obj_ids, db=pgvector_db, schema_name=schema_name, table_name=table_name
    )

    # Results should not exceed the number of IDs requested
    assert len(results) <= len(obj_ids)

    # Each returned object_id should be in our requested IDs
    for result in results:
        object_id = result[0]
        assert object_id in obj_ids


def test_query_metadata_empty_ids(pgvector_db, schema_name, table_name):
    """Test that query_metadata raises ValueError when called with an empty ID list."""
    with pytest.raises(ValueError) as excinfo:
        query_metadata(
            obj_ids=[], db=pgvector_db, schema_name=schema_name, table_name=table_name
        )

    # Verify the error message
    assert "Query_Metadata: No object ids provided." in str(excinfo.value)


def test_query_metadata_nonexistent_ids(pgvector_db, schema_name, table_name):
    """Test query_metadata with IDs that don't exist in the database."""
    # IDs that likely don't exist in the test database
    nonexistent_ids = [999999, 888888]

    results = query_metadata(
        obj_ids=nonexistent_ids,
        db=pgvector_db,
        schema_name=schema_name,
        table_name=table_name,
    )

    # Should return an empty list or a list smaller than the input
    assert len(results) < len(nonexistent_ids)


def test_query_metadata_custom_schema_table(pgvector_db, schema_name, table_name):
    """Test query_metadata with custom schema and table names."""
    # Sample object IDs
    obj_ids = [24, 1]

    # Use the schema and table name from pgvector_db fixture to ensure they're valid
    schema_name = pgvector_db.schema_name
    table_name = pgvector_db.table_name

    results = query_metadata(
        obj_ids=obj_ids, db=pgvector_db, schema_name=schema_name, table_name=table_name
    )

    # Results should be returned successfully
    assert results is not None
    assert isinstance(results, list)
