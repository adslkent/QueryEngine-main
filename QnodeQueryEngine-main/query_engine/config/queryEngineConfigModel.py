"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class SemanticSearchConfig(BaseModel):
    display_fields: List[str] = Field(..., description="The fields to display in the search results")
    top_n: int = Field(..., description="The number of results to return")
    index_name: str = Field(..., description="The name of the index to use when querying the database")
    similarity_threshold: float = Field(..., description="The similarity threshold for the semantic search")

class FulltextSearchConfig(BaseModel):
    display_fields: List[str] = Field(..., description="The fields to display in the search results")
    target_fields: List[str] = Field(..., description="The name of the table field to search in")
    top_n: int = Field(..., description="The number of results to return")

class HybridSearchConfig(BaseModel):
    display_fields: List[str] = Field(..., description="The fields to display in the hybridsearch results")
    max_workers: Optional[int] = Field(default=2, description="The number of workers to use for the parallel search")

class FusionConfig(BaseModel):
    query_top_n: int = Field(..., description="The number of results to return from the query search")
    fused_top_n: int = Field(..., description="The number of results to return from the fused search")

class RRFusionConfig(BaseModel):
    k: int = Field(..., description="The number of results to return from the RRFusion search")


class RerankerConfig(BaseModel):
    target: str = Field(..., description="The target model to use for reranking")
    top_n: int = Field(..., description="The number of results to return from the reranking")

class JinaRerankerConfig(BaseModel):
    base_url: str = Field(..., description="The base URL of the reranker")
    model_name: str = Field(..., description="The name of the model to use for the reranker")

class RAGDrafterConfig(BaseModel):
    group_num: int = Field(..., description="The number of groups to divide the documents into")
    doc_num: int = Field(..., description="The number of documents to include in each group")
    max_overlap: int = Field(..., description="The maximum number of documents that can overlap between any two groups")

# class LLMConfig(BaseModel):
#     target: str = Field(..., description="The target model to use for the search")
    
class LLMConfig(BaseModel):
    model_name: str = Field(..., description="The name of the model to use for the answer draft")
    temperature: float = Field(..., description="The temperature to use for the answer draft")
    max_tokens: int = Field(..., description="The maximum number of tokens to use for the answer draft")
    azure_api_version: Optional[str] = Field(default=None, description="The API version of the Azure OpenAI model")

class LLMEmbeddingConfig(BaseModel):
    model_name: str = Field(..., description="The name of the model to use for the embedding")
    azure_api_version: Optional[str] = Field(default=None, description="The API version of the Azure OpenAI model")
