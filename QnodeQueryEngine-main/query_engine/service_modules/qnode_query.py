"""
Qiri.ai. Copyright (c) 2024. All rights reserved.

This file defines the component functions for the qnode query engine.
"""
import os
import json
import logging
import litellm
from typing import List, Tuple, Dict
from query_engine.data_modeling.typing_hint import (
    Query,
    SearchedChunk,
    DraftAnswer,
    DraftAnswerCluster,
    CombinedSearchResult,
    AnswerScore,
    AnswerScoreCluster,
    TokenUsage,
)
from query_engine.search.hybrid_search import hybrid_search_in_parallel
from databases.vector_db.pgvector_db import PGVectorDB
from query_engine.search.sql_search import query_metadata, ChunkResult
from query_engine.data_modeling.qnodeDataFields import Metadata, Source, QnodeOutput
from query_engine.fusion.reranker import JinaReranker
from query_engine.config.queryEngineConfigModel import (
    LLMConfig,
    LLMEmbeddingConfig,
    SemanticSearchConfig,
    FulltextSearchConfig,
    HybridSearchConfig,
    FusionConfig,
    RRFusionConfig,
)
from query_engine.helper.task_manager import TaskManager
from query_engine.helper.logging_func import log_task 
from prompt_templates import load_prompt
from query_engine.helper.model_messages import format_message
from query_engine.data_modeling.exceptions import NoSearchResultException
from query_engine.service_modules.helper import embed_queries
from query_engine.data_modeling.dataModels import Answer

logger = logging.getLogger(__name__)

@log_task(start_msg="Start: Hybrid search...",
          end_msg="End: Hybrid search completed")
def get_search_results(
    queries: List[Query],
    table_name: str,
    schema_name: str,
    semantic_search_config: SemanticSearchConfig,
    fulltext_search_config: FulltextSearchConfig,
    hybrid_search_config: HybridSearchConfig,
    fusion_config: FusionConfig,
    rrfusion_config: RRFusionConfig,
    llm_embedding_config: LLMEmbeddingConfig,
    token_usage: TokenUsage,
    db_pool: PGVectorDB = None,
) -> CombinedSearchResult:
    """
    Get search results using hybrid search in parallel.

    Args:
        queries: List of query objects to search for
        table_name: Database table name
        schema_name: Database schema name
        db_config: Database configuration
        semantic_search_config: Semantic search configuration
        fulltext_search_config: Fulltext search configuration
        hybrid_search_config: Hybrid search configuration

    Returns:
        A dictionary of search results, with empty results filtered out. i.e. {(object_id, chunk_id): chunk_text }
        Example:
            {
               (1, 2): "chunk_text 1",
               (2, 3): "chunk_text 2",
               ...
            }
    """
    # Run hybrid search in parallel
    search_results = hybrid_search_in_parallel(
        queries=embed_queries(queries, llm_embedding_config, token_usage),
        table_name=table_name,
        schema_name=schema_name,
        semantic_search_config=semantic_search_config,
        fulltext_search_config=fulltext_search_config,
        hybrid_search_config=hybrid_search_config,
        fusion_config=fusion_config,
        rrfusion_config=rrfusion_config,
        max_workers=hybrid_search_config.max_workers,
        fuse_for="qnode",
        db_pool=db_pool
    )
    combined_results = {}
    for task_id, result in search_results.items():
        if isinstance(result, list) and result:
            # {"object_id-chunk_id": chunk_text}
            for obj_id, chunk_id, chunk_text in result:
                combined_results[(obj_id, chunk_id)] = chunk_text
        elif isinstance(result, str):
            logger.warning(
                f"Qnode Query: Search result for task {task_id} has exception: {result}"
            )
        else:
            logger.warning(f"Qnode Query: Search result for task {task_id} is empty")

    if not combined_results:
        message = f"No search results found for queries in {schema_name}.{table_name}"
        logger.error(message)
        raise NoSearchResultException(message)

    return combined_results

@log_task(start_msg="Start: Reranking...",
          end_msg="End: Reranking completed")
def rerank_chunks(
    chunks: List[SearchedChunk],
    query: str,
    top_n: int = 10,
) -> List[int]:
    """
    Rerank chunks using a reranker.

    Returns:
        List of indexes of the chunks, following the order of the reranked chunks.
        Example: [10, 6, 2, ...]
        This means that the chunk with index 10 is the most relevant, followed by the chunk with index 6, then the chunk with index 2, etc.
    """
    docs = [result.text for result in chunks]
    
    from query_engine.config import qnode_jina_model_config
    reranker_client = JinaReranker(
        base_url=qnode_jina_model_config.base_url,
        model_name=qnode_jina_model_config.model_name,
    )
    results = reranker_client.rerank_docs(query=query, documents=docs, top_n=top_n)
    indexes = JinaReranker.get_indexes(results)
    return indexes

def generate_context(idx_group: List[Tuple[int]], chunks: List[SearchedChunk]) -> str:
    """
    Generate a context for a draft group.

    Args:
        grouped_indexes: Grouped indexes by the RAG drafter, Each index number refers to the position of the chunk in the chunks list
        chunks: SearchedChunk object, including object_id, chunk_id, and text

    Returns:
        Context
    """
    context = ""
    for i, idx in enumerate(idx_group):
        context += f"<START_EVIDENCE {idx}> {chunks[idx].text} <END_EVIDENCE>\n"

    return context

def draft_single_answer(
    idx_group: Tuple[int],
    user_prompt: str,
    reranked_chunks: List[SearchedChunk],
    llm_config: LLMConfig,
) -> Tuple[DraftAnswer, TokenUsage]:
    context = generate_context(idx_group, reranked_chunks)
    rag_drafter_prompt = load_prompt("rag_drafter",
                                    instruction=user_prompt,
                                    evidence=context)
    messages = format_message([("system", rag_drafter_prompt)])
    result = litellm.completion(
        model=f"azure/{llm_config.model_name}",
        api_version=llm_config.azure_api_version,
        base_url=os.getenv("AZURE_AISERVICE_ENDPOINT"),
        api_key=os.getenv("AZURE_AISERVICE_API_KEY"),
        messages=messages,
        num_retries=2,
        max_tokens=llm_config.max_tokens,
        temperature=llm_config.temperature,
        response_format=Answer
    )
    parsed_response = Answer.model_validate_json(result.choices[0].message.content)
    return parsed_response.model_dump(), TokenUsage(
        prompt_tokens=result.usage.prompt_tokens,
        completion_tokens=result.usage.completion_tokens,
        total_tokens=result.usage.total_tokens
    )


@log_task(start_msg="Start: Generating draft answers...",
          end_msg="End: Draft answers generated")
def generate_draft_answers(
    grouped_indexes: List[Tuple[int]],
    user_prompt: str,
    reranked_chunks: List[ChunkResult],
    token_usage: TokenUsage,
    llm_config: LLMConfig,
    max_workers: int = 4
) -> Tuple[DraftAnswerCluster, TokenUsage]:
    """
    Generate an answer using a LLM with context.

    Args:
        user_prompt: Question from the user
        grouped_indexes: Grouped indexes by the RAG drafter, Each index number refers to the position of the chunk in the chunks list
        reranked_chunks: Reranked chunks
        llm_config: LLM configuration

    Returns:
        A dictionary of draft answers with their indexes, e.g. {"(0, 4)": answer, "(1, 2)": answer, ...}
    """
    logger.info(f"Clustered chunk indexes: {grouped_indexes}")
    search_args = [
        (
            str(idx_group),
            draft_single_answer.__name__,
            {
                "idx_group": idx_group,
                "user_prompt": user_prompt,
                "reranked_chunks": reranked_chunks,
                "llm_config": llm_config,
            },
        )
        for idx_group in grouped_indexes
    ]

    draft_answer_manager = TaskManager((draft_single_answer,), max_workers=max_workers)
    results = draft_answer_manager.execute(search_args, executor_type="thread")

    # Clear out the token usage from the draft answers
    draft_answers = {}
    for idx_group, result in results.items():
        if type(result) is tuple:
            draft_answers[idx_group] = result[0]
            token_usage["prompt_tokens"] += result[1]["prompt_tokens"]
            token_usage["completion_tokens"] += result[1]["completion_tokens"]
            token_usage["total_tokens"] += result[1]["total_tokens"]
        else:
            logger.warning(f"Qnode Query: Draft answer for task {idx_group} has exception: {result}")
    logger.debug("Draft answers: ", draft_answers)
    return draft_answers

def get_metadata(
    reranked_chunks: List[SearchedChunk],
    db: PGVectorDB,
    schema_name: str,
    table_name: str,
) -> Dict[int, Metadata]:
    # Get the object ids from the reranked indexes
    obj_ids = [chunk.object_id for chunk in reranked_chunks]
    # Get the metadata from the database
    metadata_ls = query_metadata(obj_ids, db, schema_name, table_name)

    metadata = {}
    # Convert the metadata list to a dictionary
    # The key is the object id and the value is the metadata
    for metadata_item in metadata_ls:
        metadata[metadata_item[0]] = Metadata(
            object_name_link=metadata_item[1],
            topic=metadata_item[3],
            classification=metadata_item[4],
        )

    return metadata

def verify_single_answer(question: str,
                         answer_draft: str,
                         rationale: str,
                         llm_config: LLMConfig
                         ) -> Tuple[AnswerScore, TokenUsage]:
    """
    Verify a single answer using a LLM.
    """
    prompt = load_prompt("rag_verifier",
                         question=question,
                         answer_draft=answer_draft,
                         rationale=rationale)
    messages = format_message([("system", prompt)])
    result = litellm.completion(
        model=f"azure/{llm_config.model_name}",
        api_version=llm_config.azure_api_version,
        base_url=os.getenv("AZURE_AISERVICE_ENDPOINT"),
        api_key=os.getenv("AZURE_AISERVICE_API_KEY"),
        messages=messages,
        temperature=llm_config.temperature,
        max_tokens=llm_config.max_tokens,
        response_format={"type": "json_object"}
    )
    return json.loads(result.choices[0].message.content), TokenUsage(
        prompt_tokens=result.usage.prompt_tokens,
        completion_tokens=result.usage.completion_tokens,
        total_tokens=result.usage.total_tokens
    )

@log_task(start_msg="Start: Verifying draft answers...",
          end_msg="End: Verifying draft answers completed")
def verify_answers(question: str,
                   draft_answers: DraftAnswerCluster,
                   llm_config: LLMConfig,
                   token_usage: TokenUsage,
                   max_workers: int = 4
                   ) -> Tuple[AnswerScoreCluster, TokenUsage]:
    search_args = [
        (
            str(idx_set),
            verify_single_answer.__name__,
            {
                "question": question,
                "answer_draft": draft_answer["response"],
                "rationale": draft_answer["rationale"],
                "llm_config": llm_config,
            },
        )
        for idx_set, draft_answer in draft_answers.items()
    ]

    draft_answer_manager = TaskManager((verify_single_answer,), max_workers=max_workers)
    results = draft_answer_manager.execute(search_args, executor_type="thread")
    
    answer_scores = {}
    for idx_set, result in results.items():
        answer_scores[idx_set] = result[0]
        token_usage["prompt_tokens"] += result[1]["prompt_tokens"]
        token_usage["completion_tokens"] += result[1]["completion_tokens"]
        token_usage["total_tokens"] += result[1]["total_tokens"]
    
    logger.debug("Answer scores: ", answer_scores)
    return answer_scores

def sort_draft_answers(draft_answers: DraftAnswerCluster,
                       answer_scores: AnswerScoreCluster
                       ) -> DraftAnswerCluster:
    """
    
    """
    draft_answers_sorted = {}
    # Sort the draft answers by the draft_confidence_score
    sorted_draft_answers: List[Tuple[str, AnswerScore]] = sorted(answer_scores.items(), key=lambda x: x[1]["draft_confidence_score"], reverse=True)

    for idx_set, answer_score in sorted_draft_answers:
        draft_answers_sorted[idx_set] = draft_answers[idx_set] | answer_score
    return draft_answers_sorted

@log_task(start_msg="Start: Crafting qnode output...",
          end_msg="End: Qnode output crafted")
def craft_qnode_output(
    draft_answers: DraftAnswerCluster,
    answer_scores: AnswerScoreCluster,
    metadata: Dict[int, Metadata],
    reranked_chunks: List[ChunkResult],
    token_usage: TokenUsage
) -> Tuple[QnodeOutput, TokenUsage]:
    """
    Craft a qnode output from the draft answers and metadata.
    """
    sorted_draft_answers = sort_draft_answers(draft_answers, answer_scores)

    # Craft metadata field
    metadata_fields = [
        Source(
            object_id=item.object_id,
            chunk_id=item.chunk_id,
            # chunk_text=item.text,
            metadata=metadata[item.object_id],
        )
        for item in reranked_chunks
    ]
    return QnodeOutput(answer=sorted_draft_answers, sources=metadata_fields, token_usage=token_usage)
