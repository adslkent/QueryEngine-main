"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""

import pytest
from typing import List, Set, Tuple, Any
from collections import Counter
import itertools
from query_engine.rag_tasks.rag_drafter import RAGDrafter


class TestRAGDrafter:
    """Tests for the RAGDrafter class."""

    @pytest.fixture
    def sample_docs(self) -> List[str]:
        """Sample documents for testing."""
        return ["doc1", "doc2", "doc3", "doc4", "doc5", "doc6"]

    def test_init_valid_parameters(self, sample_docs):
        """Test initialization with valid parameters."""
        drafter = RAGDrafter(docs=sample_docs, group_num=3, doc_num=2)
        assert drafter.docs == sample_docs
        assert drafter.group_num == 3
        assert drafter.doc_num == 2

    def test_init_minimum_docs(self):
        """Test initialization with minimum number of documents needed."""
        # For 3 groups of 2 docs each, we need at least 3 docs
        docs = ["doc1", "doc2", "doc3"]
        drafter = RAGDrafter(docs=docs, group_num=3, doc_num=2)
        assert drafter.docs == docs

    def test_init_insufficient_docs(self, sample_docs):
        """Test initialization with insufficient documents."""
        # 10 choose 5 = 252 combinations, but we want 300 groups
        with pytest.raises(ValueError) as excinfo:
            RAGDrafter(docs=sample_docs, group_num=300, doc_num=5)
        assert "Not enough documents" in str(excinfo.value)

    def test_draft_basic(self, sample_docs):
        """Test basic draft functionality."""
        group_num = 4
        doc_num = 2
        drafter = RAGDrafter(docs=sample_docs, group_num=group_num, doc_num=doc_num)

        result = drafter.draft()

        # Check structure
        assert isinstance(result, list)
        assert len(result) == group_num
        for group in result:
            assert isinstance(group, tuple)
            assert len(group) == doc_num
            # Each item should be from the original docs
            for item in group:
                assert item in sample_docs

    def test_draft_randomness(self, sample_docs):
        """Test that draft produces different results on multiple calls."""
        drafter = RAGDrafter(docs=sample_docs, group_num=3, doc_num=2)

        # Run multiple drafts
        results = [drafter.draft() for _ in range(10)]

        # Convert to sets for easier comparison
        result_sets = [
            set(tuple(sorted(group)) for group in draft) for draft in results
        ]

        # Check if at least some of the drafts are different
        assert len(set(map(frozenset, result_sets))) > 1

    def test_draft_all_combinations(self, sample_docs):
        """Test drafting all possible combinations."""
        # Calculate all possible combinations
        doc_num = 2
        all_possible = list(itertools.combinations(sample_docs, doc_num))
        group_num = len(all_possible)

        drafter = RAGDrafter(docs=sample_docs, group_num=group_num, doc_num=doc_num)
        result = drafter.draft()

        # Convert to sets for easier comparison
        result_set = set(result)

        # Should have used all combinations without repetition
        assert len(result_set) == group_num
        assert group_num == len(all_possible)

    def test_draft_with_overlap_basic(self, sample_docs):
        """Test basic draft_with_overlap functionality."""
        group_num = 4
        doc_num = 2
        max_overlap = 1

        drafter = RAGDrafter(docs=sample_docs, group_num=group_num, doc_num=doc_num)
        result = drafter.draft_with_overlap(max_overlap=max_overlap)

        # Check structure
        assert isinstance(result, list)
        assert len(result) == group_num
        for group in result:
            assert isinstance(group, tuple)
            assert len(group) == doc_num

    def test_draft_with_overlap_constraints(self, sample_docs):
        """Test that overlap constraints are respected."""
        group_num = 4
        doc_num = 2
        max_overlap = 1

        drafter = RAGDrafter(docs=sample_docs, group_num=group_num, doc_num=doc_num)
        result = drafter.draft_with_overlap(max_overlap=max_overlap)

        # Check overlap between any two groups
        for i in range(len(result)):
            for j in range(i + 1, len(result)):
                group1 = set(result[i])
                group2 = set(result[j])
                overlap = len(group1.intersection(group2))
                assert overlap <= max_overlap, (
                    f"Groups {i} and {j} have overlap {overlap} > {max_overlap}"
                )

    def test_draft_with_overlap_zero(self, sample_docs):
        """Test draft_with_overlap with max_overlap=0."""
        group_num = 3
        doc_num = 2

        drafter = RAGDrafter(docs=sample_docs, group_num=group_num, doc_num=doc_num)
        result = drafter.draft_with_overlap(max_overlap=0)

        # Each document should appear at most once across all groups
        all_docs = [doc for group in result for doc in group]
        doc_counts = Counter(all_docs)
        assert all(count == 1 for count in doc_counts.values()), (
            "Some documents appear more than once"
        )

    def test_draft_with_overlap_max(self, sample_docs):
        """Test draft_with_overlap with max_overlap=doc_num."""
        group_num = 3
        doc_num = 2

        drafter = RAGDrafter(docs=sample_docs, group_num=group_num, doc_num=doc_num)
        result = drafter.draft_with_overlap(max_overlap=doc_num)

        # This is equivalent to allowing any overlap, so we just check structure
        assert isinstance(result, list)
        assert len(result) == group_num
        for group in result:
            assert isinstance(group, tuple)
            assert len(group) == doc_num

    def test_draft_with_overlap_single_group(self, sample_docs):
        """Test draft_with_overlap with a single group (should behave like draft)."""
        doc_num = 2

        drafter = RAGDrafter(docs=sample_docs, group_num=1, doc_num=doc_num)

        # Both methods should return similar results for a single group
        result1 = drafter.draft()
        result2 = drafter.draft_with_overlap(max_overlap=1)

        assert len(result1) == 1
        assert len(result2) == 1
        assert len(result1[0]) == doc_num
        assert len(result2[0]) == doc_num

    def test_draft_distribution(self, sample_docs):
        """Test the distribution of documents across many draft calls."""
        group_num = 3
        doc_num = 2

        drafter = RAGDrafter(docs=sample_docs, group_num=group_num, doc_num=doc_num)

        # Run many drafts
        num_trials = 100
        all_selected = [
            doc for _ in range(num_trials) for group in drafter.draft() for doc in group
        ]
        counts = Counter(all_selected)

        # Each document should be selected roughly the same number of times
        expected_count = num_trials * group_num * doc_num / len(sample_docs)
        tolerance = 0.3  # Allow 30% deviation

        for doc, count in counts.items():
            assert abs(count - expected_count) <= expected_count * tolerance, (
                f"Document {doc} appears {count} times, expected around {expected_count}"
            )

    def test_overlap_distribution(self, sample_docs):
        """Test the distribution of overlaps across many draft_with_overlap calls."""
        group_num = 4
        doc_num = 2
        max_overlap = 1

        drafter = RAGDrafter(docs=sample_docs, group_num=group_num, doc_num=doc_num)

        # Run many drafts with overlap
        num_trials = 50
        overlap_counts = []

        for _ in range(num_trials):
            result = drafter.draft_with_overlap(max_overlap=max_overlap)
            # Count overlaps between all pairs of groups
            for i in range(len(result)):
                for j in range(i + 1, len(result)):
                    group1 = set(result[i])
                    group2 = set(result[j])
                    overlap_counts.append(len(group1.intersection(group2)))

        # Overlaps should be distributed between 0 and max_overlap
        overlap_counter = Counter(overlap_counts)

        # There should be some overlaps of each allowed size
        for i in range(max_overlap + 1):
            assert overlap_counter[i] > 0, f"No groups with overlap {i} were generated"

        # No overlaps should exceed max_overlap
        assert all(overlap <= max_overlap for overlap in overlap_counts)
