"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from typing import List, Dict, Optional
from pydantic import BaseModel, Field, ConfigDict

#Common configuration for all models
MODEL_CONFIG = ConfigDict(arbitrary_types_allowed=True)

class Metadata(BaseModel):
    filename: str = Field(description="The filename of the text chunk")
    sourcePath: str = Field(description="The source path of the text chunk")
    docId: str = Field(description="The document id of the text chunk")

class QbrainRetrieval(BaseModel):
    content: str = Field(description="The content of the text chunk")
    metadata: Metadata = Field(description="The metadata of the text chunk")
    
class TokenUsage(BaseModel):
    prompt_tokens: int = Field(default=0, description="The number of prompt tokens used")
    completion_tokens: int = Field(default=0, description="The number of completion tokens used")
    total_tokens: int = Field(default=0, description="The total number of tokens used")

class QbrainOutput(BaseModel):
    model_config = MODEL_CONFIG
    answer: Dict[str, str] = Field(description="The answer to the user prompt")
    sources: List[Metadata] = Field(description="The metadata for the answer")
    token_usage: Optional[TokenUsage] = Field(default_factory=lambda: TokenUsage(), description="The token usage for the query")