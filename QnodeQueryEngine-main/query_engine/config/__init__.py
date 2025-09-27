"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from pathlib import Path
from query_engine.config.config_parsers import QueryEngineConfigParser
qnode_engine_config = QueryEngineConfigParser(Path(__file__).parent / "qnode_engine_config.cfg")
qbrain_engine_config = QueryEngineConfigParser(Path(__file__).parent / "qbrain_engine_config.cfg")


qnode_semantic_search_config = qnode_engine_config.semantic_search_config
qnode_fulltext_search_config = qnode_engine_config.fulltext_search_config
qnode_hybrid_search_config = qnode_engine_config.hybrid_search_config
qnode_fusion_config = qnode_engine_config.fusion_config
qnode_rrfusion_config = qnode_engine_config.rrfusion_config
qnode_reranker_config = qnode_engine_config.reranker_config
qnode_jina_model_config = qnode_engine_config.jina_model_config
qnode_rag_drafter_config = qnode_engine_config.rag_drafter_config
qnode_drafter_llm_config = qnode_engine_config.drafter_llm_config
qnode_verifier_llm_config = qnode_engine_config.verifier_llm_config
qnode_llm_embedding_config = qnode_engine_config.llm_embedding_config

qbrain_semantic_search_config = qbrain_engine_config.semantic_search_config
qbrain_fulltext_search_config = qbrain_engine_config.fulltext_search_config
qbrain_hybrid_search_config = qbrain_engine_config.hybrid_search_config
qbrain_fusion_config = qbrain_engine_config.fusion_config
qbrain_rrfusion_config = qbrain_engine_config.rrfusion_config
qbrain_reranker_config = qbrain_engine_config.reranker_config
qbrain_jina_model_config = qbrain_engine_config.jina_model_config
qbrain_rag_drafter_config = qbrain_engine_config.rag_drafter_config
qbrain_drafter_llm_config = qbrain_engine_config.drafter_llm_config
qbrain_verifier_llm_config = qbrain_engine_config.verifier_llm_config
qbrain_llm_embedding_config = qbrain_engine_config.llm_embedding_config


class QnodeTableName:
    chunks = "qnode_context_chunks"
    metadata = "qnode_context_metadata"

__all__ = [
    "qnode_semantic_search_config",
    "qnode_fulltext_search_config",
    "qnode_hybrid_search_config",
    "qnode_fusion_config",
    "qnode_rrfusion_config",
    "qnode_reranker_config",
    "qnode_jina_model_config",
    "qnode_rag_drafter_config",
    "qnode_drafter_llm_config",
    "qnode_verifier_llm_config",
    "qnode_llm_embedding_config",
    "qbrain_semantic_search_config",
    "qbrain_fulltext_search_config",
    "qbrain_hybrid_search_config",
    "qbrain_fusion_config",
    "qbrain_rrfusion_config",
    "qbrain_reranker_config",
    "qbrain_jina_model_config",
    "qbrain_rag_drafter_config",
    "qbrain_drafter_llm_config",
    "qbrain_verifier_llm_config",
    "QueryEngineConfigParser",
    "QnodeTableName"
]