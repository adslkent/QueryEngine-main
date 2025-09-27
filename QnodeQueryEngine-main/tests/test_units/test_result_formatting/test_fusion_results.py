# """
# Qiri.ai. Copyright (c) 2024. All rights reserved.
# Tests for result formatting functionality
# """

# import pytest
# from typing import List, Tuple
# from query_engine.helper.result_formatting import format_for_fusion
# from query_engine.data_modeling.typing_hint import SearchResult, FusionResult


# @pytest.fixture
# def single_result() -> List[SearchResult]:
#     """Fixture providing a single search result in a group"""
#     return [
#         SearchResult(
#             object_id="doc1", chunk_id="chunk1", text="First chunk", score=0.95
#         )
#     ]


# @pytest.fixture
# def multiple_results() -> List[SearchResult]:
#     """Fixture providing multiple search results in a group"""
#     return [
#         SearchResult(
#             object_id="doc1", chunk_id="chunk1", text="First chunk", score=0.95
#         ),
#         SearchResult(
#             object_id="doc2", chunk_id="chunk2", text="Second chunk", score=0.85
#         ),
#         SearchResult(
#             object_id="doc3", chunk_id="chunk3", text="Third chunk", score=0.75
#         ),
#     ]


# @pytest.fixture
# def multiple_groups() -> Tuple[List[SearchResult]]:
#     """Fixture providing multiple groups of search results"""
#     semantic_results = [
#         SearchResult(
#             object_id="doc1", chunk_id="chunk1", text="First chunk", score=0.95
#         ),
#         SearchResult(
#             object_id="doc2", chunk_id="chunk2", text="Second chunk", score=0.85
#         ),
#     ]

#     fulltext_results = [
#         SearchResult(
#             object_id="doc2", chunk_id="chunk2", text="Second chunk", score=0.92
#         ),
#         SearchResult(
#             object_id="doc3", chunk_id="chunk3", text="Third chunk", score=0.82
#         ),
#     ]

#     return (semantic_results, fulltext_results)


# def test_format_single_result(single_result):
#     """Test formatting a single search result"""
#     # Call the function with a tuple containing one list of search results
#     formatted = format_for_fusion((single_result,))

#     # Verify the format
#     assert len(formatted) == 1
#     assert "fusion" in formatted[0]

#     # Check the single result is correctly formatted
#     fusion_dict = formatted[0]["fusion"]
#     assert len(fusion_dict) == 1

#     # Get the first (and only) fusion result
#     fusion_result = next(iter(fusion_dict.values()))
#     assert fusion_result == 0.95


# def test_format_multiple_results(multiple_results):
#     """Test formatting multiple search results in a group"""
#     # Call the function with a tuple containing one list of multiple search results
#     formatted = format_for_fusion((multiple_results,))

#     # Verify the format
#     assert len(formatted) == 1
#     assert "fusion" in formatted[0]

#     # Check all results are included
#     fusion_dict = formatted[0]["fusion"]
#     assert len(fusion_dict) == 3

#     # Verify all chunk IDs are keys in the dictionary
#     assert set(fusion_dict.keys()) == {"doc1-chunk1", "doc2-chunk2", "doc3-chunk3"}

#     # Verify the values have the correct scores
#     scores = {value for value in fusion_dict.values()}
#     assert scores == {0.95, 0.85, 0.75}


# def test_format_multiple_groups(multiple_groups):
#     """Test formatting multiple groups of search results"""
#     # Call the function with multiple result groups
#     formatted = format_for_fusion(multiple_groups)

#     # Verify the format
#     assert len(formatted) == 2

#     # First group should have 2 results
#     assert "fusion" in formatted[0]
#     fusion_dict_1 = formatted[0]["fusion"]
#     assert len(fusion_dict_1) == 2

#     # Second group should have 2 results
#     assert "fusion" in formatted[1]
#     fusion_dict_2 = formatted[1]["fusion"]
#     assert len(fusion_dict_2) == 2

#     # Verify chunk IDs in first group
#     assert set(fusion_dict_1.keys()) == {"doc1-chunk1", "doc2-chunk2"}

#     # Verify chunk IDs in second group
#     assert set(fusion_dict_2.keys()) == {"doc2-chunk2", "doc3-chunk3"}

#     # Verify scores in first group
#     scores_1 = {value for value in fusion_dict_1.values()}
#     assert scores_1 == {0.95, 0.85}

#     # Verify scores in second group
#     scores_2 = {value for value in fusion_dict_2.values()}
#     assert scores_2 == {0.92, 0.82}


# def test_format_empty_input():
#     """Test formatting an empty input"""
#     formatted = format_for_fusion(())
#     assert formatted == []


# def test_format_empty_group():
#     """Test formatting a group with no results"""
#     formatted = format_for_fusion(([],))

#     assert len(formatted) == 0
#     assert formatted == []
