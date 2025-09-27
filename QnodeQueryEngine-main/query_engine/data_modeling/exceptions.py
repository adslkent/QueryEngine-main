"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from dataclasses import dataclass

@dataclass
class NoSearchResultException(Exception):
    """
    Exception raised when no search results are found.
    """
    message: str = "No search results found"
    
    def __str__(self):
        return self.message
    
    def __repr__(self):
        return self.message
    
    

