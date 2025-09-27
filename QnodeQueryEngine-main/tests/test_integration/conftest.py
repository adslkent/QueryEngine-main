import os
import pytest
import pytest_asyncio
import litellm

from pathlib import Path
from query_engine.config.config_parsers import QueryEngineConfigParser
from databases.vector_db.pgvector_db import PGVectorDB

# Test configuration file path
TEST_CONFIG_PATH = (
    Path(__file__).parent / "test_config" / "test_query_engine_config.cfg"
)


@pytest.fixture
def query_engine_config():
    """Fixture to provide the configuration for the query engine."""
    return QueryEngineConfigParser(path=TEST_CONFIG_PATH)


@pytest.fixture
def table_name():
    """Fixture to provide table name."""
    return "qnode_context_chunks"


@pytest.fixture
def schema_name():
    """Fixture to provide schema name."""
    return "qnode_quantum_computing"

@pytest.fixture
def query_engine_config():
    """Fixture to provide query engine configuration."""
    return QueryEngineConfigParser(path=TEST_CONFIG_PATH)

@pytest_asyncio.fixture
async def pgvectordb():
    db = PGVectorDB(min_size=5, max_size=20)
    await db.ainit_pool()
    yield db
    await db.aclose()


@pytest_asyncio.fixture
async def aquery_vectors(query_engine_config, sample_queries):
    """Fixture to provide query vectors."""
    queries = [query["sub_query"] for query in sample_queries]
    embeddings = litellm.embedding(
        model=f"azure/{query_engine_config.llm_embedding_config.model_name}",
        api_version=query_engine_config.llm_embedding_config.azure_api_version,
        api_base=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        input=queries
    )
    return [embedding["embedding"] for embedding in embeddings.data]


@pytest.fixture
def query_vectors(query_engine_config, sample_queries):
    """Fixture to provide query vectors."""
    queries = [query["sub_query"] for query in sample_queries]
    embeddings = litellm.embedding(
        model=f"azure/{query_engine_config.llm_embedding_config.model_name}",
        api_version=query_engine_config.llm_embedding_config.azure_api_version,
        api_base=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        input=queries
    )
    return [embedding["embedding"] for embedding in embeddings.data]


@pytest.fixture
@pytest.mark.asyncio
async def asubquery_vectors(query_engine_config, sample_queries):
    """Fixture to provide query vectors."""
    queries = [query["sub_query"] for query in sample_queries]
    embeddings = litellm.embedding(
        model=f"azure/{query_engine_config.llm_embedding_config.model_name}",
        api_version=query_engine_config.llm_embedding_config.azure_api_version,
        api_base=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        input=queries
    )
    return [
        {
            "sub_query": embedding["embedding"],
            "intent": query["intent"],
            "entities": query["entities"],
        }
        for embedding, query in zip(embeddings.data, sample_queries)
    ]

@pytest.fixture
def subquery_vectors(query_engine_config, sample_queries):
    """Fixture to provide query vectors."""
    queries = [query["sub_query"] for query in sample_queries]
    embeddings = litellm.embedding(
        model=f"azure/{query_engine_config.llm_embedding_config.model_name}",
        api_version=query_engine_config.llm_embedding_config.azure_api_version,
        api_base=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        input=queries
    )
    return [
        {
            "sub_query": embedding["embedding"],
            "intent": query["intent"],
            "entities": query["entities"],
        }
        for embedding, query in zip(embeddings.data, sample_queries)
    ]
