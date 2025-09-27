# """
# Qiri.ai. Copyright (c) 2024. All rights reserved.

# Helper functions for formatting search results to fit downstream tasks, like fusion, reranking, etc.
# """
# import logging
# from typing import List, Tuple
# from query_engine.data_modeling.typing_hint import SearchResult, FusionResultGroup, ParallelSearchResult

# logger = logging.getLogger(__name__)

# def format_for_fusion(result_groups: Tuple[List[SearchResult]]) -> List[FusionResultGroup]:
#     """
#     Format search results to fit the fusion result format.
    
#     Example:
#         result_groups = (
#             # From search task 1, e.g. semantic search
#             [SearchResult(object_id="doc1", chunk_id="chunk1", score=0.95),
#              SearchResult(object_id="doc2", chunk_id="chunk2", score=0.85)],
#             # From search task 2, e.g. fulltext search
#             [SearchResult(object_id="doc2", chunk_id="chunk2", score=0.92),
#              SearchResult(object_id="doc3", chunk_id="chunk3", score=0.82)]
#         )
#         format_for_fusion(result_groups)
#         >>> [
#             {"fusion": {"doc1-chunk1": 0.95, "doc2-chunk2": 0.85}}, # Formatted results from semantic search
#             {"fusion": {"doc2-chunk2": 0.92, "doc3-chunk3": 0.82}}  # Formatted results from fulltext search
#         ]
#     """
#     fusion_groups = []

#     for results in result_groups:
#         # Skip empty result groups
#         if not results:
#             continue
        
#         fusion_group = {"fusion": {f"{result.object_id}-{result.chunk_id}": result.score for result in results}}
#         fusion_groups.append(fusion_group)
    
#     return fusion_groups

# def parse_ids(ids: str) -> Tuple[str, str]:
#     """
#     Parse the doc ids of the search results to the object id and chunk id.

#     Returns:
#         Tuple[str, str]: The object id and chunk id in order.
#     """
#     return ids.split("-")

# def get_doc_ids(results: ParallelSearchResult) -> List[str]:
#     """
#     Get the doc ids from the parallel search results and remove repetitive ones efficiently.
    
#     Args:
#         results: The parallel search results from hybrid_search_in_parallel.
        
#     Returns:
#         List[str]: List of doc ids.

#     Example:
#         results = {
#                 "query0": {"doc1-chunk1": 0.95, "doc2-chunk2": 0.85},
#                 "query1": {"doc2-chunk2": 0.92, "doc3-chunk3": 0.82}
#             }
#         get_doc_ids(results)
#         >>> ["doc1-chunk1", "doc2-chunk2", "doc3-chunk3"]
#     """
#     # Use a set comprehension to collect unique (object_id, chunk_id) tuples in one pass
#     unique_ids = set()
    
#     for task_name, task_results in results.items():
#         # Skip if task_results is empty
#         if not task_results:
#             continue
            
#         # Add all document IDs from this task to the set
#         for doc_id in task_results.keys():
#             try:
#                 unique_ids.add(doc_id)
#             except Exception as e:
#                 logger.error(f"Error parsing doc_id {doc_id}: {str(e)}")
#                 continue
    
#     return list(unique_ids)

    
# def format_reranked_results(results):
#     """
#     Format the reranked results to fit the reranking result format.
#     """
#     # docs = results["results"]
#     # formatted_results = {}
#     # for doc in docs:
#     #     formatted_results[doc["index"]] = doc["document"]
    
#     return [result["index"] for result in results["results"]]