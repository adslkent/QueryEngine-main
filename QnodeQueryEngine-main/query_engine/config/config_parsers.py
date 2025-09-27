"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from pathlib import Path
from thinc.api import Config
from dataclasses import dataclass, field
from query_engine.config.queryEngineConfigModel import (
    SemanticSearchConfig,
    FulltextSearchConfig,
    HybridSearchConfig,
    FusionConfig,
    RRFusionConfig,
    RerankerConfig,
    JinaRerankerConfig,
    RAGDrafterConfig,
    LLMConfig,
    LLMEmbeddingConfig
)

class ConfigParser:
    """
    A class to parse the configuration file.
    """
    def __init__(self, path: str | Path):
        self._path = path

    def load_config(self) -> Config:
        new_config = Config().from_disk(path=self._path)
        return new_config
    
@dataclass
class QueryEngineConfigParser:
    path: str | Path = field(default=Path(__file__).parent / "qnode_engine_config.cfg",
                            metadata={"description": "The path to the configuration file."})

    def __post_init__(self):
        self.config = ConfigParser(self.path).load_config()

    def get_config(self) -> Config:
        return self.config

    @property
    def semantic_search_config(self) -> SemanticSearchConfig:
        """
        Get the semantic search configuration.
        """
        return SemanticSearchConfig(display_fields=self.config["search"]["semantic"]["display_fields"],
                                    top_n=self.config["search"]["semantic"]["top_n"],
                                    index_name=self.config["search"]["semantic"]["index_name"],
                                    similarity_threshold=self.config["search"]["semantic"]["similarity_threshold"])
        
    @property
    def fulltext_search_config(self) -> Config:
        """
        Get the fulltext search configuration.
        """
        return FulltextSearchConfig(display_fields=self.config["search"]["fulltext"]["display_fields"],
                                    target_fields=self.config["search"]["fulltext"]["target_fields"],
                                    top_n=self.config["search"]["fulltext"]["top_n"])
    
    @property
    def hybrid_search_config(self) -> HybridSearchConfig:
        """
        Get the hybrid search configuration.
        """
        return HybridSearchConfig(display_fields=self.config["search"]["hybrid"]["display_fields"],
                                  max_workers=self.config["search"]["hybrid"]["parallel"]["max_workers"])
    
    @property
    def fusion_config(self) -> FusionConfig:
        """
        Get the fusion configuration.
        """
        return FusionConfig(query_top_n=self.config["search"]["fusion"]["query_top_n"],
                            fused_top_n=self.config["search"]["fusion"]["fused_top_n"])

    @property
    def rrfusion_config(self) -> RRFusionConfig:
        """
        Get the RRFusion configuration.
        """
        return RRFusionConfig(k=self.config["search"]["fusion"]["rrf"]["k"])

    @property
    def reranker_config(self) -> RerankerConfig:
        """
        Get the reranker configuration.
        """
        return RerankerConfig(target=self.config["reranker"]["target"],
                              top_n=self.config["reranker"]["top_n"])
    
    @property
    def jina_model_config(self) -> JinaRerankerConfig:
        """
        Get the reranker model configuration.
        """
        return JinaRerankerConfig(base_url=self.config["reranker"]["jina"]["base_url"],
                                   model_name=self.config["reranker"]["jina"]["model_name"])
    
    @property
    def rag_drafter_config(self) -> RAGDrafterConfig:
        """
        Get the RAG drafter configuration.
        """
        return RAGDrafterConfig(group_num=self.config["rag-drafter"]["group_num"],
                                doc_num=self.config["rag-drafter"]["doc_num"],
                                max_overlap=self.config["rag-drafter"]["max_overlap"])
    
    @property
    def drafter_llm_config(self) -> LLMConfig:
        """
        Get the model configuration.
        """
        return LLMConfig(model_name=self.config["qnode_task"]["draft_answer"]["model_name"],
                         temperature=self.config["qnode_task"]["draft_answer"]["temperature"],
                         max_tokens=self.config["qnode_task"]["draft_answer"]["max_tokens"],
                         azure_api_version=self.config["qnode_task"]["draft_answer"]["azure_api_version"])
        
    @property
    def verifier_llm_config(self) -> LLMConfig:
        """
        Get the model configuration.
        """
        return LLMConfig(model_name=self.config["qnode_task"]["verify_answer"]["model_name"],
                         temperature=self.config["qnode_task"]["verify_answer"]["temperature"],
                         max_tokens=self.config["qnode_task"]["verify_answer"]["max_tokens"],
                         azure_api_version=self.config["qnode_task"]["verify_answer"]["azure_api_version"])
    
    @property
    def llm_embedding_config(self) -> LLMEmbeddingConfig:
        """
        Get the model embedding configuration.
        """
        return LLMEmbeddingConfig(model_name=self.config["qnode_task"]["embedding"]["model_name"],
                                  azure_api_version=self.config["qnode_task"]["embedding"]["azure_api_version"])


