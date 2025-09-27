"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from typing import Callable, TypeVar, Dict, Any, List, Tuple, Optional
from typing_extensions import TypedDict
from dataclasses import dataclass, field

T = TypeVar('T')

#==============================================================
# Task Executor
#==============================================================
TaskName =  str
TaskFn = Callable[..., T]
TaskArgs = Dict[str, Any]
FnName = str

@dataclass
class TaskWithArgs:
    name: TaskName
    fn: TaskFn
    args: TaskArgs

#==============================================================
# Fusion
#==============================================================
ObjectId = int
ChunkId = int
ChunkText = str
FusedScore = float

FusedResult = Tuple[ObjectId, ChunkId, ChunkText, FusedScore]

@dataclass
class SearchResult:
    object_id: str = field(metadata=dict(description="The ID of a document."))
    chunk_id: str = field(metadata=dict(description="The ID of a chunk of a document."))
    text: str = field(metadata=dict(description="The text of a chunk of a document."))
    score: float = field(metadata=dict(description="The score of the chunk for the query."))
    rank: int = field(metadata=dict(description="The rank of the chunk for the query."))

@dataclass
class SearchedChunk:
    object_id: str = field(metadata=dict(description="The ID of a document."))
    chunk_id: str = field(metadata=dict(description="The ID of a chunk of a document."))
    text: str = field(metadata=dict(description="The text of a chunk of a document."))
    

# class FusionResult(TypedDict):
#     doc_id: str
#     score: float

# class FusionResultGroup(TypedDict):
#     group_name: str = "fusion"
#     result: FusionResult


#==============================================================
# Hybrid Search
#==============================================================
class Query(TypedDict):
    sub_query: str
    intent: str
    entities: List[str]

class ParallelSearchResult(TypedDict):
    task_name: str = field(metadata=dict(description="The name of the task that was executed in a worker."))
    result: FusedResult = field(metadata=dict(description="The result of the task that was executed in a worker."))

class CombinedSearchResult(TypedDict):
    item_id: Tuple[ObjectId, ChunkId]
    text: ChunkText

#==============================================================
# Model
#==============================================================
class FormattedMessage(TypedDict):
    role: str
    content: str
    
class TokenUsage(TypedDict):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

#==============================================================
# RAG Verifier
#==============================================================
class AnswerScore(TypedDict):
    self_consistency_score: float
    self_reflection_score: float
    draft_confidence_score: float

class AnswerScoreCluster(TypedDict):
    idx_set: str = field(metadata=dict(description="The index set of the reranked chunks."))
    answer_score: AnswerScore = field(metadata=dict(description="The answer score for the answer to the user query."))

#==============================================================
# Output
#==============================================================
@dataclass
class DraftAnswer:
    response: str = field(metadata=dict(description="The response to the user query."))
    rationale: str = field(metadata=dict(description="The rationale for the response to the user query."))
    answer_score: Optional[AnswerScore] = field(metadata=dict(description="The answer score for the response to the user query."))

class DraftAnswerCluster(TypedDict):
    idx_set: str = field(metadata=dict(description="The index set of the reranked chunks."))
    answer: DraftAnswer = field(metadata=dict(description="The answer to the user query."))