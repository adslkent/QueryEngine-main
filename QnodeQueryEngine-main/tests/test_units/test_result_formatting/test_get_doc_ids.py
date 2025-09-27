# """
# Qiri.ai. Copyright (c) 2024. All rights reserved.
# """

# import pytest
# from query_engine.helper.result_formatting import get_doc_ids
# import logging


# def test_get_doc_ids_basic():
#     """Test basic functionality of get_doc_ids with simple results."""
#     # Basic input with a few document IDs
#     results = {
#         "query0": {"doc1-chunk1": 0.95, "doc2-chunk2": 0.85},
#         "query1": {"doc4-chunk4": 0.92, "doc3-chunk3": 0.82},
#     }

#     doc_ids = get_doc_ids(results)
#     print(doc_ids)
#     # Verify unique document IDs are correctly extracted
#     assert isinstance(doc_ids, list)
#     assert len(doc_ids) == 4
#     assert "doc1-chunk1" in doc_ids
#     assert "doc2-chunk2" in doc_ids
#     assert "doc3-chunk3" in doc_ids
#     assert "doc4-chunk4" in doc_ids


# def test_get_doc_ids_duplicates():
#     """Test get_doc_ids with duplicate IDs across different tasks."""
#     # Input with duplicate IDs across different tasks
#     results = {
#         "query0": {"doc1-chunk1": 0.95, "doc2-chunk2": 0.85},
#         "query1": {"doc2-chunk2": 0.92, "doc3-chunk3": 0.82},
#     }

#     doc_ids = get_doc_ids(results)

#     # Verify duplicate IDs are only included once
#     assert isinstance(doc_ids, list)
#     assert len(doc_ids) == 3
#     assert "doc1-chunk1" in doc_ids
#     assert "doc2-chunk2" in doc_ids
#     assert "doc3-chunk3" in doc_ids


# def test_get_doc_ids_empty_results():
#     """Test get_doc_ids with empty results."""
#     # Input with empty results
#     results = {}

#     doc_ids = get_doc_ids(results)

#     # Verify empty list is returned
#     assert isinstance(doc_ids, list)
#     assert len(doc_ids) == 0


# def test_get_doc_ids_partial_empty():
#     """Test get_doc_ids with some empty task results."""
#     # Input with some empty task results
#     results = {
#         "query0": {},  # Empty task results
#         "query1": {"doc1-chunk1": 0.95, "doc2-chunk2": 0.85},
#     }

#     doc_ids = get_doc_ids(results)

#     # Verify only IDs from non-empty tasks are included
#     assert isinstance(doc_ids, list)
#     assert len(doc_ids) == 2
#     assert "doc1-chunk1" in doc_ids
#     assert "doc2-chunk2" in doc_ids


# def test_get_doc_ids_all_empty_tasks():
#     """Test get_doc_ids with all empty task results."""
#     # Input with all empty task results
#     results = {"query0": {}, "query1": {}}

#     doc_ids = get_doc_ids(results)

#     # Verify empty list is returned
#     assert isinstance(doc_ids, list)
#     assert len(doc_ids) == 0


# def test_get_doc_ids_large_dataset():
#     """Test get_doc_ids with a large number of document IDs."""
#     # Generate a large dataset
#     large_results = {
#         f"query{i // 100}": {
#             f"doc{j}-chunk{j}": {"score": 0.9 - (j / 1000), "text": f"Sample text {j}"}
#             for j in range(i, i + 100)
#         }
#         for i in range(0, 1000, 100)
#     }

#     doc_ids = get_doc_ids(large_results)

#     # Verify all unique IDs are included
#     assert isinstance(doc_ids, list)
#     assert len(doc_ids) == 1000

#     # Check a few random IDs
#     assert "doc50-chunk50" in doc_ids
#     assert "doc500-chunk500" in doc_ids
#     assert "doc999-chunk999" in doc_ids
