# """
# Qiri.ai. Copyright (c) 2024. All rights reserved.
# """

# import pytest
# from query_engine.service_module.qnode_query import convert_queries


# # ===============================================================
# # Test convert_queries
# # ===============================================================


# @pytest.mark.asyncio
# async def test_convert_queries_structure(monkeypatch, llm_model_config):
#     """Test that convert_queries correctly transforms the query structure."""
#     # Skip test if not using OpenAI
#     if llm_model_config.target != "openai":
#         pytest.skip("Test only runs with OpenAI configuration")

#     # Sample queries with text sub_queries
#     sample_queries = [
#         {
#             "sub_query": "What is quantum computing?",
#             "intent": "definition",
#             "entities": ["quantum computing"],
#         },
#         {
#             "sub_query": "How do neural networks work?",
#             "intent": "explanation",
#             "entities": ["neural networks"],
#         },
#     ]

#     # Mock the get_query_embeddings function to return predictable embeddings
#     async def mock_get_embeddings(queries, llm_model_config):
#         # Return a simple mock embedding for each query
#         return [[0.1, 0.2, 0.3] for _ in queries]

#     # Apply the monkeypatch
#     monkeypatch.setattr(
#         "query_engine.service_module.qnode_query.get_query_embeddings",
#         mock_get_embeddings,
#     )

#     # Collect results from the async generator
#     converted = []
#     async for query in convert_queries(sample_queries, llm_model_config):
#         converted.append(query)

#     # Verify structure and content
#     assert len(converted) == len(sample_queries)

#     for i, query in enumerate(converted):
#         # Check that sub_query is now an embedding vector
#         assert isinstance(query["sub_query"], list)
#         assert all(isinstance(value, float) for value in query["sub_query"])

#         # Check that intent and entities are preserved
#         assert query["intent"] == sample_queries[i]["intent"]
#         assert query["entities"] == sample_queries[i]["entities"]


# @pytest.mark.asyncio
# async def test_convert_queries_with_actual_embeddings(llm_model_config):
#     """Test convert_queries with real embedding API (integration test)."""
#     # Skip test if not using OpenAI
#     if llm_model_config.target != "openai":
#         pytest.skip("Test only runs with OpenAI configuration")

#     # Simple queries
#     queries = [
#         {
#             "sub_query": "What is artificial intelligence?",
#             "intent": "definition",
#             "entities": ["AI"],
#         },
#     ]

#     # Convert using real embedding API
#     converted = []
#     async for query in convert_queries(queries, llm_model_config):
#         converted.append(query)

#     # Verify conversion
#     assert len(converted) == 1
#     assert isinstance(converted[0]["sub_query"], list)
#     # OpenAI embeddings are normalized vectors, so values should be between -1 and 1
#     assert all(-1 <= value <= 1 for value in converted[0]["sub_query"])
#     # Verify metadata preservation
#     assert converted[0]["intent"] == "definition"
#     assert converted[0]["entities"] == ["AI"]


# @pytest.mark.asyncio
# async def test_convert_queries_empty_list(monkeypatch, llm_model_config):
#     """Test convert_queries with an empty list of queries."""
#     # Skip test if not using OpenAI
#     if llm_model_config.target != "openai":
#         pytest.skip("Test only runs with OpenAI configuration")

#     # Mock get_query_embeddings to handle empty list
#     async def mock_get_embeddings(queries, llm_model_config):
#         return []

#     monkeypatch.setattr(
#         "query_engine.service_module.qnode_query.get_query_embeddings",
#         mock_get_embeddings,
#     )

#     # Convert empty list
#     converted = []
#     async for query in convert_queries([], llm_model_config):
#         converted.append(query)

#     # Should result in empty list
#     assert len(converted) == 0
