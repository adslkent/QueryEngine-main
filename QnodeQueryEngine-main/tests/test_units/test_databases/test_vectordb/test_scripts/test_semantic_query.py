"""
Unit tests for semantic_query.sql template rendering
"""

from databases.vector_db.scripts import load_sql


def test_semantic_query_basic():
    """Test basic semantic query with default parameters"""
    sql = load_sql(
        "semantic_query",
        table_name="documents",
        display_fields="id, title, content",
        top_n=5,
        query_vector=[0.1, 0.2, 0.3, 0.4, 0.5],
    )

    # Remove comments
    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )

    expected = """SELECT id, title, content, 1 - (embedding <=> [0.1, 0.2, 0.3, 0.4, 0.5]::vector) AS similarity_score
FROM documents
ORDER BY similarity_score
DESC LIMIT 5"""

    assert sql.strip() == expected.strip()


def test_semantic_query_single_field():
    """Test semantic query with a single display field"""
    sql = load_sql(
        "semantic_query",
        table_name="embeddings",
        display_fields="content",
        top_n=10,
        query_vector=[0.5, 0.5],
    )

    # Remove comments
    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )

    expected = """SELECT content, 1 - (embedding <=> [0.5, 0.5]::vector) AS similarity_score
FROM embeddings
ORDER BY similarity_score
DESC LIMIT 10"""

    assert sql.strip() == expected.strip()


def test_semantic_query_different_top_n():
    """Test semantic query with different top_n values"""
    sql = load_sql(
        "semantic_query",
        table_name="vectors",
        display_fields="id, data",
        top_n=20,
        query_vector=[0.1, 0.1, 0.1],
    )

    # Remove comments
    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )

    expected = """SELECT id, data, 1 - (embedding <=> [0.1, 0.1, 0.1]::vector) AS similarity_score
FROM vectors
ORDER BY similarity_score
DESC LIMIT 20"""

    assert sql.strip() == expected.strip()


def test_semantic_query_large_vector():
    """Test semantic query with a larger vector"""
    # Create a vector with 10 dimensions
    vector = [0.1 * i for i in range(10)]

    sql = load_sql(
        "semantic_query",
        table_name="embeddings",
        display_fields="id, text",
        top_n=5,
        query_vector=vector,
    )

    # Remove comments
    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )

    # Check other parts of the query
    assert "SELECT id, text" in sql
    assert "FROM embeddings" in sql
    assert "ORDER BY similarity_score" in sql
    assert "DESC LIMIT 5" in sql


def test_semantic_query_structure():
    """Test that the generated SQL has the correct structure"""
    sql = load_sql(
        "semantic_query",
        table_name="test_table",
        display_fields="col1, col2",
        top_n=3,
        query_vector=[0.1, 0.2],
    )

    # Check query components
    assert "SELECT col1, col2" in sql
    assert "FROM test_table" in sql
    assert "ORDER BY similarity_score" in sql
    assert "DESC LIMIT 3" in sql

    # Check the similarity calculation
    assert "1 - (embedding <=> " in sql
    assert "::vector) AS similarity_score" in sql

    # Check parameter inclusion
    assert "test_table" in sql
    assert "[0.1, 0.2]" in sql.replace(" ", "") or "0.1,0.2" in sql.replace(" ", "")
