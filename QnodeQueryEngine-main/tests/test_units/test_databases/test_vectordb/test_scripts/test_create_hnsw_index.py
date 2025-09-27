"""
Unit tests for create_hnsw_index.sql template rendering
"""

from databases.vector_db.scripts import load_sql


def test_create_hnsw_index_basic():
    """Test basic HNSW index creation with default parameters"""
    sql = load_sql(
        "create_hnsw_index",  # .sql extension will be added automatically
        index_name="idx_embeddings_hnsw",
        table_name="documents",
        column_name="embedding",
        distance_function="vector_l2_ops",
        m=16,
        ef_construction=64,
    )
    # sql ignores any lines starting with --
    # so we need to remove them
    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )
    expected = """CREATE INDEX idx_embeddings_hnsw ON documents
USING hnsw (embedding vector_l2_ops)
WITH (m=16, ef_construction=64);"""

    assert sql.strip() == expected.strip()


def test_create_hnsw_index_cosine_distance():
    """Test HNSW index creation with cosine distance"""
    sql = load_sql(
        "create_hnsw_index",  # .sql extension will be added automatically
        index_name="idx_vectors_cosine",
        table_name="vectors",
        column_name="vector",
        distance_function="vector_cosine_ops",
        m=32,
        ef_construction=128,
    )

    sql = "\n".join(
        [line for line in sql.strip().split("\n") if not line.startswith("--")]
    )
    expected = """CREATE INDEX idx_vectors_cosine ON vectors
USING hnsw (vector vector_cosine_ops)
WITH (m=32, ef_construction=128);"""

    assert sql.strip() == expected.strip()
