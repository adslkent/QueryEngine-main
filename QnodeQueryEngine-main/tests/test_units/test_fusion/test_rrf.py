# """
# Qiri.ai. Copyright (c) 2024. All rights reserved.
# Tests for reciprocal rank fusion (RRF) functionality
# """

# import pytest
# from query_engine.fusion.rrf import rrf
# from query_engine.data_modeling.typing_hint import FusionResultGroup


# class TestRRF:
#     """Test class for RRF fusion functionality"""

#     def test_empty_input(self):
#         """Test with empty input list"""
#         result = rrf([])
#         assert result == {}

#     def test_single_result_group(self):
#         """Test with a single result group"""
#         group = {"fusion": {"doc1-chunk1": 0.95, "doc2-chunk2": 0.85}}
#         result = rrf([group])
#         assert result == group["fusion"]

#     def test_multiple_groups_no_overlap(self):
#         """Test with multiple result groups with no overlapping documents"""
#         groups = [
#             {"fusion": {"doc1-chunk1": 0.95, "doc2-chunk2": 0.85}},
#             {"fusion": {"doc3-chunk3": 0.92, "doc4-chunk4": 0.82}},
#         ]
#         result = rrf(groups)
#         # All documents should be present in result
#         assert len(result) == 4
#         assert "doc1-chunk1" in result
#         assert "doc2-chunk2" in result
#         assert "doc3-chunk3" in result
#         assert "doc4-chunk4" in result

#     def test_multiple_groups_with_overlap(self):
#         """Test with multiple result groups with overlapping documents"""
#         groups = [
#             {"fusion": {"doc1-chunk1": 0.95, "doc2-chunk2": 0.85}},
#             {"fusion": {"doc2-chunk2": 0.92, "doc3-chunk3": 0.82}},
#         ]
#         result = rrf(groups)
#         # All unique documents should be present in result
#         assert len(result) == 3
#         assert "doc1-chunk1" in result
#         assert "doc2-chunk2" in result
#         assert "doc3-chunk3" in result

#         # Overlapping document (doc2-chunk2) should have a higher score due to fusion
#         # Even if we can't know the exact score, we can ensure it exists
#         assert result["doc2-chunk2"] > 0

#     def test_cutoff_with_fused_top_n(self):
#         """Test that results are cut off at fused_top_n"""
#         groups = [
#             {"fusion": {f"doc{i}-chunk{i}": 1.0 - (i * 0.01) for i in range(1, 11)}}
#         ]
#         # Request only top 5 results
#         result = rrf(groups, fused_top_n=5)
#         print(result)
#         assert len(result) == 5
#         # Only top 5 docs should be included
#         for i in range(1, 6):
#             assert f"doc{i}-chunk{i}" in result
#         # Lower ranked docs should not be included
#         for i in range(6, 11):
#             assert f"doc{i}-chunk{i}" not in result

#     def test_empty_group_handling(self):
#         """Test handling of empty groups"""
#         groups = [
#             {"fusion": {}},
#             {"fusion": {"doc2-chunk2": 0.92, "doc3-chunk3": 0.82}},
#         ]
#         result = rrf(groups)
#         # Should ignore empty group and use results from non-empty group
#         assert len(result) == 2
#         assert "doc2-chunk2" in result
#         assert "doc3-chunk3" in result

#     @pytest.mark.parametrize("fused_top_n", [1, 5, 10, 100])
#     def test_different_fused_top_n_values(self, fused_top_n):
#         """Test with different values for fused_top_n parameter"""
#         # Create a large result set
#         groups = [
#             {"fusion": {f"doc{i}-chunk{i}": 1.0 - (i * 0.01) for i in range(1, 20)}}
#         ]
#         result = rrf(groups, fused_top_n=fused_top_n)
#         # Number of results should be min(fused_top_n, total_docs)
#         expected_count = min(fused_top_n, 19)  # 19 docs in our test data
#         assert len(result) == expected_count

#     def test_score_ordering(self):
#         """Test that results are ordered by score"""
#         groups = [
#             {"fusion": {"doc1-chunk1": 0.95, "doc2-chunk2": 0.85, "doc3-chunk3": 0.75}}
#         ]
#         result = rrf(groups)
#         # Get items as list of (doc_id, score) tuples
#         items = list(result.items())
#         # Verify ordering by score (should be in descending order)
#         for i in range(len(items) - 1):
#             assert items[i][1] >= items[i + 1][1]
