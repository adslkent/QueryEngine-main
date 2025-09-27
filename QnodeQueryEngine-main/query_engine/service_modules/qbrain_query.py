"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import os
import litellm
from typing import List, Tuple
from prompt_templates import load_prompt
from query_engine.helper.model_messages import format_message
from databases.vector_db.pgvector_db import PGVectorDB
from query_engine.service_modules.helper import embed_queries
from query_engine.search.hybrid_search import hybrid_search_in_parallel
from query_engine.data_modeling.typing_hint import (
    Query,
    TokenUsage,
)
from query_engine.config.queryEngineConfigModel import (
    SemanticSearchConfig,
    FulltextSearchConfig,
    HybridSearchConfig,
    FusionConfig,
    RRFusionConfig,
    LLMEmbeddingConfig,
    LLMConfig,
)
from query_engine.data_modeling.qbrainDataFields import QbrainRetrieval, Metadata
from query_engine.data_modeling.dataModels import Answer

def get_result_results(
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
    db_pool: PGVectorDB = None
) -> List[QbrainRetrieval]:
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
        fuse_for="qbrain",
        db_pool=db_pool
    )
    retrieved_results = []
    doc_ids = set()
    
    for task_id, sub_query_results in search_results.items():
      if sub_query_results:
        for result in sub_query_results:
          doc_ID, content, filename, source_path = result
          if doc_ID in doc_ids:
            continue
          doc_ids.add(doc_ID)
          chunk_text = content["chunk_text"] if "chunk_text" in content else content.get("text", "")
          metadata = Metadata(filename=filename, sourcePath=source_path, docId=str(doc_ID))
          result = QbrainRetrieval(content=str(chunk_text), metadata=metadata)
          retrieved_results.append(result)
    
    return retrieved_results
  
def generate_context(retrieved_results: List[QbrainRetrieval]) -> Tuple[str, List[Metadata]]:
  """
  Craft the reference context for the query.
  """
  context = ""
  doc_ids = set()
  metadata = []
  for i, result in enumerate(retrieved_results):
    if result.metadata.docId not in doc_ids:
      metadata.append(result.metadata)
      doc_ids.add(result.metadata.docId)
      context += f"<START_EVIDENCE {i}> {result.content} <END_EVIDENCE>\n"
  return context, metadata

def generate_draft_answer(context: str, user_prompt: str, llm_config: LLMConfig) -> str:
  """
  Generate a draft answer for the query.
  """
  rag_drafter_prompt = load_prompt("rag_drafter_detailed",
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
  
  # result = litellm.completion(
  #     model="gemini/gemini-2.5-flash-preview-05-20", 
  #     api_key=os.getenv("GEMINI_API_KEY"),
  #     messages=[{"role": "user", "content": rag_drafter_prompt}],
  #     num_retries=2,
  #     reasoning_effort="low",
  #     # max_tokens=1024,
  #     temperature=llm_config.temperature,
  #     response_format={"type": "json_object"}
  # )
  # print(result.choices[0].message.content)
  parsed_response = Answer.model_validate_json(result.choices[0].message.content)
  return parsed_response.model_dump(), TokenUsage(
        prompt_tokens=result.usage.prompt_tokens,
        completion_tokens=result.usage.completion_tokens,
        total_tokens=result.usage.total_tokens
    )