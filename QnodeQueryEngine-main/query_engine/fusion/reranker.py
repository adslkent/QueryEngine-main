"""
Qiri.ai. Copyright (c) 2024. All rights reserved.

This module provides reranking capabilities for search results 
using external reranking services like Jina.
"""
import os
import httpx
import logging
from typing import List, Dict, Any, Optional, TypedDict
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


class RerankedDocument(TypedDict):
    """Type definition for a reranked document."""
    index: int
    document: str
    score: float


class RerankerResponse(TypedDict):
    """Type definition for the reranker response."""
    id: str
    results: List[RerankedDocument]
    meta: Dict[str, Any]


class RerankerException(Exception):
    """Base exception for reranker errors."""
    pass


class RerankerAPIError(RerankerException):
    """Exception raised when the reranker API returns an error."""
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"Reranker API error (HTTP {status_code}): {message}")


class RerankerTimeoutError(RerankerException):
    """Exception raised when a reranker request times out."""
    pass


@dataclass
class JinaReranker:
    """
    A client for the Jina AI reranking service.
    
    The Jina Reranker takes a query and a list of documents,
    and returns the documents reranked by relevance to the query.
    
    Attributes:
        base_url: The base URL for the Jina API
        model_name: The name of the reranker model to use
        api_key: The API key for authentication (defaults to JINA_API_KEY env var)
        timeout: HTTP request timeout in seconds
    """
    base_url: str
    model_name: str
    api_key: str = field(default_factory=lambda: os.getenv('JINA_API_KEY', ''))
    timeout: float = 60.0
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if not self.api_key:
            logger.warning("No Jina API key provided. Set JINA_API_KEY environment variable or pass api_key parameter.")
        
        if not self.base_url.startswith(("http://", "https://")):
            self.base_url = f"https://{self.base_url}"
    
    @staticmethod
    def get_indexes(results: List[RerankedDocument]) -> List[int]:
        """
        Extract the indexes from the reranked documents.

        Example:
            results = [{"index": 0, "document": {"text": "..."}, "relevance_score": 0.95},
                      {"index": 1, "document": {"text": "..."}, "relevance_score": 0.90},
                      ...
                      ]
            return [0, 1, ...]
        """
        return [result["index"] for result in results]

    def rerank_docs(self,
                    query: str,
                    documents: List[str],
                    top_n: int = 10) -> List[RerankedDocument]:
        """
        Rerank documents using Jina Reranker API.

        Args:
            query: The query to rerank the documents against
            documents: The list of document texts to rerank
            top_n: The number of top documents to return (default: 10)
            
        Returns:
            A list of reranked documents with their scores and indices.
            Example: [{"index": 0, "document": {"text": "..."}, "relevance_score": 0.95},
                      {"index": 1, "document": {"text": "..."}, "relevance_score": 0.90},
                      ...
                      ]
            
        Raises:
            RerankerAPIError: If the API returns an error response
            RerankerTimeoutError: If the request times out
            RerankerException: For other reranking errors
        """
        if not documents:
            logger.warning("Empty document list provided for reranking")
            raise RerankerException("Empty document list provided for reranking")
            
        if not query:
            logger.warning("Empty query provided for reranking")
            raise RerankerException("Empty query provided for reranking")
            
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        data = {
            "model": self.model_name,
            "query": query,
            "top_n": min(top_n, len(documents)),  # Ensure top_n doesn't exceed document count
            "documents": documents
        }
        
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(self.base_url, headers=headers, json=data)
                
            response.raise_for_status()  # Raise exception for 4XX/5XX responses
            
            response_data = response.json()
            self._validate_response(response_data)
            
            # Extract and return just the results array from the response
            return response_data["results"]
            
        except httpx.TimeoutException as e:
            logger.error(f"Reranker request timed out: {str(e)}")
            raise RerankerTimeoutError(f"Request to Jina Reranker timed out after {self.timeout}s")
            
        except httpx.HTTPStatusError as e:
            logger.error(f"Reranker API error: {str(e)}")
            raise RerankerAPIError(e.response.status_code, e.response.text)
            
        except (ValueError, KeyError) as e:
            logger.error(f"Error parsing reranker response: {str(e)}")
            raise RerankerException(f"Failed to parse reranker response: {str(e)}")
            
        except Exception as e:
            logger.error(f"Unexpected error in reranker: {str(e)}")
            raise RerankerException(f"Unexpected error: {str(e)}")

    def _validate_response(self, response_data: Dict[str, Any]) -> None:
        """
        Validate the structure of the response data.
        
        Args:
            response_data: The JSON response data from the API
            
        Raises:
            RerankerException: If the response data structure is invalid
        """
        if not isinstance(response_data, dict):
            raise RerankerException("Invalid response format: expected a dictionary")
            
        if "results" not in response_data:
            raise RerankerException("Invalid response: 'results' field missing")
            
        if not isinstance(response_data["results"], list):
            raise RerankerException("Invalid response: 'results' field is not a list")
            
        # Check each result has the expected structure
        for i, result in enumerate(response_data["results"]):
            if not isinstance(result, dict):
                raise RerankerException(f"Invalid result at index {i}: expected a dictionary")
                
            if "index" not in result or "document" not in result or "relevance_score" not in result:
                raise RerankerException(f"Invalid result at index {i}: missing required fields")
