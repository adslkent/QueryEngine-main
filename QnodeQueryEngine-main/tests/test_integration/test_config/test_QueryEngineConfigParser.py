"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""

import pytest
from pathlib import Path
from query_engine.config.config_parsers import QueryEngineConfigParser
from query_engine.config.queryEngineConfigModel import (
    SemanticSearchConfig,
    FulltextSearchConfig,
    HybridSearchConfig,
    RerankerConfig,
    RAGDrafterConfig,
    LLMConfig,
    LLMEmbeddingConfig,
    JinaRerankerConfig,
)

# Path to test config file
TEST_CONFIG_PATH = Path(__file__).parent / "test_query_engine_config.cfg"


@pytest.fixture
def config_parser() -> QueryEngineConfigParser:
    """Create a QueryEngineConfigParser instance with the test config file."""
    # We'll need to patch the implementation to use search.semantic instead of semantic_search
    return QueryEngineConfigParser(path=TEST_CONFIG_PATH)

# ===============================================================
# Test get_semantic_search_config
# ===============================================================
def test_get_semantic_search_config_returns_correct_object_type(config_parser: QueryEngineConfigParser):
    """Test that get_semantic_search_config returns a SemanticSearchConfig object."""
    print("CONFIG PARSER:", config_parser)
    config = config_parser.semantic_search_config
    assert isinstance(config, SemanticSearchConfig)


def test_get_semantic_search_config_display_fields(config_parser: QueryEngineConfigParser):
    """Test that the display_fields value is correctly extracted and parsed."""
    config = config_parser.semantic_search_config
    expected_display_fields = ["object_id", "chunk_id", "chunk_text"]
    assert config.display_fields == expected_display_fields


def test_get_semantic_search_config_top_n(config_parser: QueryEngineConfigParser):
    """Test that the top_n value is correctly extracted."""
    config = config_parser.semantic_search_config
    assert config.top_n == 50


def test_get_semantic_search_config_index_name(config_parser: QueryEngineConfigParser):
    """Test that the index_name value is correctly extracted."""
    config = config_parser.semantic_search_config
    assert config.index_name == "chunk_hnsw_consine_index"


def test_semantic_search_config_fields_access(config_parser: QueryEngineConfigParser):
    """Test that the fields of the returned config can be accessed as expected."""
    config = config_parser.semantic_search_config

    # Access fields through object attributes
    assert len(config.display_fields) == 3
    assert "object_id" in config.display_fields
    assert "chunk_id" in config.display_fields
    assert "chunk_text" in config.display_fields
    assert config.top_n > 0
    assert isinstance(config.index_name, str)


# ===============================================================
# Test get_fulltext_search_config
# ===============================================================
def test_get_fulltext_search_config_returns_correct_object_type(config_parser: QueryEngineConfigParser):
    """Test that get_fulltext_search_config returns a FulltextSearchConfig object."""
    config = config_parser.fulltext_search_config
    assert isinstance(config, FulltextSearchConfig)


def test_get_fulltext_search_config_display_fields(config_parser: QueryEngineConfigParser):
    """Test that the display_fields value is correctly extracted and parsed."""
    config = config_parser.fulltext_search_config
    expected_display_fields = ["object_id", "chunk_id", "chunk_text"]
    assert config.display_fields == expected_display_fields


def test_get_fulltext_search_config_target_field(config_parser: QueryEngineConfigParser):
    """Test that the target_field value is correctly extracted."""
    config = config_parser.fulltext_search_config
    assert config.target_field == "chunk_text"


def test_get_fulltext_search_config_top_n(config_parser: QueryEngineConfigParser):
    """Test that the top_n value is correctly extracted."""
    config = config_parser.fulltext_search_config
    assert config.top_n == 50


def test_fulltext_search_config_fields_access(config_parser: QueryEngineConfigParser):
    """Test that the fields of the returned config can be accessed as expected."""
    config = config_parser.fulltext_search_config

    # Access fields through object attributes
    assert len(config.display_fields) == 3
    assert "object_id" in config.display_fields
    assert "chunk_id" in config.display_fields
    assert "chunk_text" in config.display_fields
    assert isinstance(config.target_field, str)
    assert config.target_field == "chunk_text"
    assert config.top_n > 0
    assert isinstance(config.top_n, int)


# ===============================================================
# Test get_hybrid_search_config
# ===============================================================
def test_get_hybrid_search_config_returns_correct_object_type(config_parser: QueryEngineConfigParser):
    """Test that get_hybrid_search_config returns a HybridSearchConfig object."""
    config = config_parser.hybrid_search_config
    assert isinstance(config, HybridSearchConfig)


def test_get_hybrid_search_config_fused_top_n(config_parser: QueryEngineConfigParser):
    """Test that the fused_top_n value is correctly extracted."""
    config = config_parser.fusion_config
    assert config.fused_top_n == 10


def test_get_hybrid_search_config_max_workers(config_parser: QueryEngineConfigParser):
    """Test that the max_workers value is correctly extracted."""
    config = config_parser.hybrid_search_config
    assert config.max_workers == 32


def test_hybrid_search_config_fields_access(config_parser: QueryEngineConfigParser):
    """Test that the fields of the returned config can be accessed as expected."""
    config = config_parser.fusion_config

    # Access fields through object attributes
    assert config.fused_top_n > 0
    assert isinstance(config.fused_top_n, int)
    assert config.query_top_n > 0
    assert isinstance(config.query_top_n, int)

# ===============================================================
# Test get_reranker_config
# ===============================================================
def test_get_reranker_config_returns_correct_object_type(config_parser: QueryEngineConfigParser):
    """Test that get_reranker_config returns a RerankerConfig object."""
    config = config_parser.reranker_config
    assert isinstance(config, RerankerConfig)


def test_get_reranker_config_target(config_parser: QueryEngineConfigParser):
    """Test that the target value is correctly extracted."""
    config = config_parser.reranker_config
    assert config.target == "jina"


def test_reranker_config_fields_access(config_parser: QueryEngineConfigParser):
    """Test that the fields of the returned config can be accessed as expected."""
    config = config_parser.reranker_config

    # Access fields through object attributes
    assert isinstance(config.target, str)
    assert config.target == "jina"


def test_reranker_config_parameter_types(config_parser: QueryEngineConfigParser):
    """Test that the parameter types are correct in the RerankerConfig."""
    config = config_parser.reranker_config
    
    # Check parameter types
    assert isinstance(config.target, str)


# ===============================================================
# Test get_jina_model_config
# ===============================================================
def test_get_jina_model_config_returns_correct_object_type(config_parser: QueryEngineConfigParser):
    """Test that get_jina_model_config returns a RerankerModelConfig object."""
    config = config_parser.jina_model_config
    assert isinstance(config, JinaRerankerConfig)


def test_get_jina_model_config_base_url(config_parser: QueryEngineConfigParser):
    """Test that the base_url value is correctly extracted."""
    config = config_parser.jina_model_config
    assert config.base_url == "https://api.jina.ai/v1/rerank"


def test_get_jina_model_config_model_name(config_parser: QueryEngineConfigParser):
    """Test that the model_name value is correctly extracted."""
    config = config_parser.jina_model_config
    assert config.model_name == "jina-reranker-v2-base-multilingual"


def test_jina_model_config_fields_access(config_parser: QueryEngineConfigParser):
    """Test that the fields of the returned config can be accessed as expected."""
    config = config_parser.jina_model_config

    # Access fields through object attributes
    assert isinstance(config.base_url, str)
    assert config.base_url.startswith("https://")
    assert isinstance(config.model_name, str)
    assert len(config.model_name) > 0


def test_jina_model_config_parameter_types(config_parser: QueryEngineConfigParser):
    """Test that the parameter types are correct in the RerankerModelConfig."""
    config = config_parser.jina_model_config

    # Check parameter types
    assert isinstance(config.base_url, str)
    assert isinstance(config.model_name, str)


# ===============================================================
# Test get_rag_drafter_config
# ===============================================================
def test_get_rag_drafter_config_returns_correct_object_type(config_parser: QueryEngineConfigParser):
    """Test that get_rag_drafter_config returns a RAGDrafterConfig object."""
    config = config_parser.rag_drafter_config
    assert isinstance(config, RAGDrafterConfig)


def test_get_rag_drafter_config_group_num(config_parser: QueryEngineConfigParser):
    """Test that the group_num value is correctly extracted."""
    config = config_parser.rag_drafter_config
    assert config.group_num == 10


def test_get_rag_drafter_config_doc_num(config_parser: QueryEngineConfigParser):
    """Test that the doc_num value is correctly extracted."""
    config = config_parser.rag_drafter_config
    assert config.doc_num == 2


def test_get_rag_drafter_config_max_overlap(config_parser: QueryEngineConfigParser):
    """Test that the max_overlap value is correctly extracted."""
    config = config_parser.rag_drafter_config
    assert config.max_overlap == 4


def test_rag_drafter_config_fields_access(config_parser: QueryEngineConfigParser):
    """Test that the fields of the returned config can be accessed as expected."""
    config = config_parser.rag_drafter_config

    # Access fields through object attributes
    assert isinstance(config.group_num, int)
    assert config.group_num > 0
    assert isinstance(config.doc_num, int)
    assert config.doc_num > 0
    assert isinstance(config.max_overlap, int)
    assert config.max_overlap >= 0


def test_rag_drafter_config_parameter_types(config_parser: QueryEngineConfigParser):
    """Test that the parameter types are correct in the RAGDrafterConfig."""
    config = config_parser.rag_drafter_config

    # Check parameter types
    assert isinstance(config.group_num, int)
    assert isinstance(config.doc_num, int)
    assert isinstance(config.max_overlap, int)


# ===============================================================
# Test get_model_config
# ===============================================================
def test_get_model_config_returns_correct_object_type(config_parser: QueryEngineConfigParser):
    """Test that get_model_config returns an LLMConfig object."""
    config = config_parser.drafter_llm_config
    assert isinstance(config, LLMConfig)
    assert config.model_name == "gpt-4o"
    assert config.temperature == 0.1
    assert config.max_tokens == 640
    assert config.azure_api_version == "2024-05-01-preview"


def test_get_llm_embedding_config_returns_correct_object_type(config_parser: QueryEngineConfigParser):
    """Test that get_llm_embedding_config returns an LLMEmbeddingConfig object."""
    config = config_parser.llm_embedding_config
    assert isinstance(config, LLMEmbeddingConfig)
    assert config.model_name == "text-embedding-3-small"
    assert config.azure_api_version == "2023-05-15"