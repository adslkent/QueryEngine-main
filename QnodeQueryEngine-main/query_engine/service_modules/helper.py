"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import os
import litellm
from typing import List, Generator
from query_engine.data_modeling.typing_hint import (
    Query,
    TokenUsage,
)
from query_engine.config.queryEngineConfigModel import (
    LLMEmbeddingConfig
)

def embed_queries(
    queries: List[Query],
    embedding_config: LLMEmbeddingConfig,
    token_usage: TokenUsage
) -> Generator[Query, None, None]:
    """
    Convert queries to a list of strings.
    """
    sub_queries = [query["sub_query"] for query in queries]
    
    embeddings = litellm.embedding(
        model=f"azure/{embedding_config.model_name}",
        api_version=embedding_config.azure_api_version,
        api_base=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        input=sub_queries
    )
    
    token_usage["prompt_tokens"] += embeddings.usage.prompt_tokens
    token_usage["completion_tokens"] += embeddings.usage.completion_tokens
    token_usage["total_tokens"] += embeddings.usage.total_tokens
    
    for i, embedding in enumerate(embeddings.data):
        yield {
            "sub_query": embedding["embedding"],
            "intent": queries[i]["intent"],
            "entities": queries[i]["entities"],
        }
