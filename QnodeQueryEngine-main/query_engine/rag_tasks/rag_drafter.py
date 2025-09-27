"""
Qiri.ai. Copyright (c) 2024. All rights reserved.

This file defines a RAGDrafter class that creates document groups for Retrieval-Augmented Generation (RAG) systems.

The RAGDrafter class takes a list of documents and creates specified number of groups with controlled document count per group.

The RAGDrafter class offers two drafting methods:
- draft(): Creates random document groups with no overlap control
- draft_with_overlap(): Creates groups with controlled maximum overlap between groups
"""
from dataclasses import dataclass, field
import random
import itertools
from typing import List, Tuple, Any

@dataclass
class RAGDrafter:
    docs: List[Any]  # List of document IDs or other items to group
    group_num: int = field(default=5,
                           metadata={"description": "Number of groups to divide the documents into"})
    doc_num: int = field(default=2,
                         metadata={"description": "Number of documents to include in each group"})

    
    def __post_init__(self):
        """
        Validate the input parameters and prepare the drafter.
        """
        # Ensure we have enough documents to create the required groups
        total_combinations = len(list(itertools.combinations(self.docs, self.doc_num)))
        if total_combinations < self.group_num:
            raise ValueError(
                f"Not enough documents to create {self.group_num} groups with {self.doc_num} docs each. "
                f"With {len(self.docs)} docs, you can only create {total_combinations} unique groups."
            )
    
    def draft(self) -> List[Tuple[Any, ...]]:
        """
        Create random groups of documents.
        
        Returns:
            List[Tuple[Any, ...]]: A list of tuples, where each tuple is a group of documents.

        Example:
            RAGDrafter(docs=["doc1", "doc2", "doc3", "doc4", "doc5"], group_num=2, doc_num=2)
            -> [("doc1", "doc2"), ("doc3", "doc4")]
        """
        # Generate all possible combinations of the documents with size doc_num
        all_combinations = list(itertools.combinations(self.docs, self.doc_num))
        
        # Randomly sample group_num combinations without replacement
        selected_combinations = random.sample(all_combinations, self.group_num)
        
        return selected_combinations
    
    def draft_with_overlap(self, max_overlap: int = 1) -> List[Tuple[Any, ...]]:
        """
        Create random groups of documents with controlled overlap between groups.
        
        Args:
            max_overlap: Maximum number of documents that can overlap between any two groups.
            
        Returns:
            List[Tuple[Any, ...]]: A list of tuples, where each tuple is a group of documents.

        Example:
            RAGDrafter(docs=["doc1", "doc2", "doc3", "doc4", "doc5"], group_num=4, doc_num=2)
            -> [("doc1", "doc2"), ("doc3", "doc4"), ("doc1", "doc3"), ("doc2", "doc4")]
        """
        if self.group_num <= 1:
            return self.draft()
        
        # Start with one random combination
        all_combinations = list(itertools.combinations(self.docs, self.doc_num))
        selected_combinations = [random.choice(all_combinations)]
        
        # Keep track of items already used
        used_items_count = {item: 1 for item in selected_combinations[0]}
        
        for _ in range(self.group_num - 1):
            # Score each remaining combination based on overlap with existing selections
            candidates = []
            for combo in all_combinations:
                if combo in selected_combinations:
                    continue
                
                # Calculate overlap score
                overlap = sum(used_items_count.get(item, 0) for item in combo)
                if overlap <= max_overlap * len(selected_combinations):
                    candidates.append((combo, overlap))
            
            if not candidates:
                # If no suitable candidates, just pick a random one
                remaining = [c for c in all_combinations if c not in selected_combinations]
                if not remaining:
                    break  # No more combinations available
                new_combo = random.choice(remaining)
            else:
                # Pick a combination with appropriate overlap
                min_overlap = min(c[1] for c in candidates)
                best_candidates = [c[0] for c in candidates if c[1] == min_overlap]
                new_combo = random.choice(best_candidates)
            
            # Add the new combination
            selected_combinations.append(new_combo)
            
            # Update used items count
            for item in new_combo:
                used_items_count[item] = used_items_count.get(item, 0) + 1
        
        return selected_combinations

# if __name__ == "__main__":
#     drafter = RAGDrafter(docs=["doc1", "doc2", "doc3", "doc4", "doc5"])
#     print(drafter.draft())
#     print(drafter.draft_with_overlap())