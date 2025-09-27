"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import os
from dataclasses import dataclass, field

@dataclass
class VectorDB:
    # url: str = field(default_factory=lambda: os.getenv("VECTOR_DB_URL"))
    # api_key: str = field(default_factory=lambda: os.getenv("VECTOR_DB_API_KEY"))
    
    def connect_db(self):
        """
        Connect to the vector database.
        """
        raise NotImplementedError

    def aconnect_db(self):
        """
        Asynchronous Connection: Connect to the vector database.
        """
        raise NotImplementedError
    
    def create_collection(self):
        """
        Create a collection in the vector database.
        """
        raise NotImplementedError

    def insert_vectors(self):
        """
        Add vectors to the vector database.
        """
        raise NotImplementedError
    
    def semantic_search(self):
        """
        Perform a semantic search on the vector database.
        """
        raise NotImplementedError
    
    async def asemantic_search(self):
        """
        Perform a semantic search on the vector database.
        """
        raise NotImplementedError
    
    def fulltext_search(self):
        """
        Perform a full text search on the vector database.
        """
        raise NotImplementedError
    
    async def afulltext_search(self):
        """
        Perform a full text search on the vector database.
        """
        raise NotImplementedError

    def rrf(self):
        """
        Perform a rrf on the vector database.
        """
        raise NotImplementedError
    
    def arrf(self):
        """
        Perform a arrf on the vector database.
        """
        raise NotImplementedError