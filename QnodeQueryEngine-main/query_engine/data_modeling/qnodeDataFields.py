"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from typing import List, Dict, Optional
from pydantic import BaseModel, Field, ConfigDict
from query_engine.data_modeling.typing_hint import Query

#Common configuration for all models
MODEL_CONFIG = ConfigDict(arbitrary_types_allowed=True)

class Metadata(BaseModel):
    object_name_link: str = Field(description="The name link of the text chunk")
    # object_content: str = Field(description="The content of the text chunk")
    topic: str = Field(description="The topic of the text chunk")
    classification: str = Field(description="The classification of the text chunk")

class Source(BaseModel):
    object_id: int = Field(description="The object id of the text chunk")
    chunk_id: int = Field(description="The chunk id of the text chunk")
    # chunk_text: str = Field(description="The text of the text chunk")
    metadata: Metadata = Field(description="The metadata of the text chunk")

class QNodeQuery(BaseModel):
    model_config = MODEL_CONFIG
    user_prompt: str = Field(description="The user prompt for the query")
    sub_queries: List[Query] = Field(description="The sub queries, each with a sub query, intent and entities, for the query")


class TokenUsage(BaseModel):
    prompt_tokens: int = Field(default=0, description="The number of prompt tokens used")
    completion_tokens: int = Field(default=0, description="The number of completion tokens used")
    total_tokens: int = Field(default=0, description="The total number of tokens used")

class QnodeOutput(BaseModel):
    model_config = MODEL_CONFIG
    answer: Dict[str, Dict] = Field(description="The answer to the user prompt")
    sources: List[Source] = Field(description="The metadata for the answer")
    token_usage: Optional[TokenUsage] = Field(default_factory=lambda: TokenUsage(), description="The token usage for the query")