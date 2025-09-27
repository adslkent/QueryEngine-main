"""
Unit tests for check_index_exists.sql template rendering
"""

from databases.vector_db.scripts import load_sql


def test_check_index_exists_basic():
    """Test basic index existence check"""
    sql = load_sql(
        "check_index_exists", index_name="idx_embeddings_hnsw", table_name="documents"
    )

    # Remove comments
    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )

    expected = """SELECT indexname 
FROM pg_indexes 
WHERE indexname = idx_embeddings_hnsw AND tablename = documents;"""

    assert sql.strip() == expected.strip()


def test_check_index_exists_different_names():
    """Test index existence check with different names"""
    sql = load_sql(
        "check_index_exists", index_name="idx_vectors_cosine", table_name="embeddings"
    )

    # Remove comments
    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )

    expected = """SELECT indexname 
FROM pg_indexes 
WHERE indexname = idx_vectors_cosine AND tablename = embeddings;"""

    assert sql.strip() == expected.strip()


def test_check_index_exists_with_special_chars():
    """Test index existence check with names containing special characters"""
    sql = load_sql(
        "check_index_exists", index_name="idx_test_123", table_name="test_table_456"
    )

    # Remove comments
    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )

    expected = """SELECT indexname 
FROM pg_indexes 
WHERE indexname = idx_test_123 AND tablename = test_table_456;"""

    assert sql.strip() == expected.strip()


def test_check_index_exists_query_structure():
    """Test that the generated SQL has the correct structure"""
    sql = load_sql(
        "check_index_exists", index_name="test_index", table_name="test_table"
    )

    # Remove comments
    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )

    expected = """SELECT indexname 
FROM pg_indexes 
WHERE indexname = test_index AND tablename = test_table;"""

    assert sql.strip() == expected.strip()
