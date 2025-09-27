"""
Qiri.ai. Copyright (c) 2024. All rights reserved.

This file defines the service layers (`process_qnode_query`) for the Qnode API.

The service layers are responsible for:
- Processing the query
- Reranking the results
- Generating a draft of the results
- Verifying the draft answers
- Getting the metadata
- Crafting the output
"""
import logging
import logging.config
from query_engine.logging import logging_config_path
from query_engine.helper.logging_func import log_task
from query_engine.service_modules.qnode_query import (
    get_search_results,
    rerank_chunks,
    generate_draft_answers,
    verify_answers,
    get_metadata,
    craft_qnode_output
)
from query_engine.config import (
    qnode_semantic_search_config,
    qnode_fulltext_search_config,
    qnode_hybrid_search_config,
    qnode_fusion_config,
    qnode_rrfusion_config,
    qnode_reranker_config,
    qnode_llm_embedding_config,
    qnode_rag_drafter_config,
    qnode_drafter_llm_config,
    qnode_verifier_llm_config,
    QnodeTableName
)
from query_engine.data_modeling.qnodeDataFields import QNodeQuery
from query_engine.data_modeling.qnodeDataFields import QnodeOutput
from query_engine.data_modeling.typing_hint import SearchedChunk
from query_engine.rag_tasks.rag_drafter import RAGDrafter
from databases.vector_db import PGVectorDB
from query_engine.data_modeling.typing_hint import TokenUsage

logging.config.fileConfig(logging_config_path, disable_existing_loggers=False)
logger = logging.getLogger(__name__)

@log_task(start_msg="Start: Processing QNode query...", 
          end_msg="End: QNode query processed")
def process_qnode_query(
    query: QNodeQuery,
    schema_name: str,
    db: PGVectorDB
) -> QnodeOutput:
    logger.info(f"Query on QNode {schema_name}.")
    token_usage = TokenUsage(prompt_tokens=0, completion_tokens=0, total_tokens=0)
    
    # 1. Parse the schema name
    chunk_table_name = QnodeTableName.chunks
    metadata_table_name = QnodeTableName.metadata

    # 2. Run subqueries in parallel using hybrid search
    search_results = get_search_results(
        queries=query.sub_queries,
        table_name=chunk_table_name,
        schema_name=schema_name,
        semantic_search_config=qnode_semantic_search_config,
        fulltext_search_config=qnode_fulltext_search_config,
        hybrid_search_config=qnode_hybrid_search_config,
        fusion_config=qnode_fusion_config,
        rrfusion_config=qnode_rrfusion_config,
        llm_embedding_config=qnode_llm_embedding_config,
        token_usage=token_usage,
        db_pool=db
    )

    searched_chunks = [SearchedChunk(object_id=obj_id,
                                     chunk_id=chunk_id,
                                     text=chunk_text)
                                     for (obj_id, chunk_id), chunk_text in search_results.items()]

    # 3. Rerank the results using a reranker
    reranked_indexes = rerank_chunks(chunks=searched_chunks,
                                     query=query.user_prompt,
                                     top_n=qnode_reranker_config.top_n)
    reranked_chunks = [searched_chunks[idx] for idx in reranked_indexes]

    # 3. Generate a draft of the results
    drafter = RAGDrafter(
        docs=[i for i in range(len(reranked_indexes))],
        group_num=qnode_rag_drafter_config.group_num,
        doc_num=qnode_rag_drafter_config.doc_num
    )
    # The indexes are the indexes of the reranked chunks
    grouped_indexes = drafter.draft_with_overlap(max_overlap=qnode_rag_drafter_config.max_overlap)

    # 4. Generate output
    draft_answers = generate_draft_answers(
        user_prompt=query.user_prompt,
        grouped_indexes=grouped_indexes,
        reranked_chunks=reranked_chunks,
        token_usage=token_usage,
        llm_config=qnode_drafter_llm_config,
        max_workers=qnode_hybrid_search_config.max_workers
    )

    #5. Verify the draft answers
    answer_scores = verify_answers(
        question=query.user_prompt,
        draft_answers=draft_answers,
        llm_config=qnode_verifier_llm_config,
        token_usage=token_usage,
        max_workers=qnode_hybrid_search_config.max_workers
    )

    # 6. Get the metadata
    metadata = get_metadata(
        reranked_chunks=reranked_chunks,
        db=db,
        schema_name=schema_name,
        table_name=metadata_table_name
    )

    # 6. Craft the output
    output = craft_qnode_output(
        draft_answers=draft_answers,
        answer_scores=answer_scores,
        metadata=metadata,
        reranked_chunks=reranked_chunks,
        token_usage=token_usage
    )
    # logger.info(f"QNode query output: {output}")
    return output                                