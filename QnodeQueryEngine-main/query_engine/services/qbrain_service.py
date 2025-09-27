"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import logging
import logging.config
from query_engine.logging import logging_config_path
from query_engine.service_modules.qbrain_query import (
  get_result_results,
  generate_context,
  generate_draft_answer
)
from databases.vector_db import PGVectorDB
from query_engine.data_modeling.typing_hint import TokenUsage
from query_engine.data_modeling.qnodeDataFields import QNodeQuery
from query_engine.config import (
    qbrain_semantic_search_config,
    qbrain_fulltext_search_config,
    qbrain_hybrid_search_config,
    qbrain_fusion_config,
    qbrain_rrfusion_config,
    qbrain_llm_embedding_config,
    qbrain_drafter_llm_config
)
from query_engine.data_modeling.qbrainDataFields import QbrainOutput
from query_engine.helper.logging_func import log_task

logging.config.fileConfig(logging_config_path, disable_existing_loggers=False)
logger = logging.getLogger(__name__)

@log_task(start_msg="Start: Processing QBrain query...", 
          end_msg="End: QBrain query processed")
def process_qbrain_query(
  query: QNodeQuery,
  schema_name: str,
  db: PGVectorDB
  ) -> QbrainOutput:
  
  token_usage = TokenUsage(prompt_tokens=0, completion_tokens=0, total_tokens=0)
  
  # 1. Get hybrid search results
  results = get_result_results(
    queries=query.sub_queries,
    table_name="qbrain_context_metadata",
    schema_name=schema_name,
    semantic_search_config=qbrain_semantic_search_config,
    fulltext_search_config=qbrain_fulltext_search_config,
    hybrid_search_config=qbrain_hybrid_search_config,
    fusion_config=qbrain_fusion_config,
    rrfusion_config=qbrain_rrfusion_config,
    llm_embedding_config=qbrain_llm_embedding_config,
    token_usage=token_usage,
    db_pool=db
  )
  if not results:
    return None
  
  # 2. Generate context
  context, metadata = generate_context(results)
  # 3. Generate draft answer
  draft_answer, token_usage = generate_draft_answer(context, query.user_prompt, qbrain_drafter_llm_config)
  
  # 4. Craft qbrain output
  qbrain_output = QbrainOutput(
    answer=draft_answer,
    sources=metadata,
    token_usage=token_usage
  )
  
  return qbrain_output