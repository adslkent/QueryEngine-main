"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import os
import logging
from typing import List, Tuple, Literal
from psycopg_pool import ConnectionPool, AsyncConnectionPool
from contextlib import contextmanager, asynccontextmanager
from databases.vector_db.base_db import VectorDB
from dataclasses import dataclass, field
from databases.vector_db.scripts import load_sql
from databases.helpers.error_handling import (
    QueryError,
    handle_execute_error
)
from databases.helpers.db_helpers import using_embedding_index
logger = logging.getLogger(__name__)

@dataclass
class PGVectorDB(VectorDB):
    host: str = field(default_factory=lambda: os.getenv("POSTGRESQL_HOST"))
    db_name: str = field(default_factory=lambda: os.getenv("POSTGRESQL_DB"))
    user: str = field(default_factory=lambda: os.getenv("POSTGRESQL_USER"))
    password: str = field(default_factory=lambda: os.getenv("POSTGRESQL_PASSWORD"))
    autocommit: bool = field(default=True,
                             metadata={"description": "Whether to autocommit transactions"})
    table_name: str = field(default=None,
                            metadata={"description": "The name of the default table to query"})
    schema_name: str = field(default=None,
                             metadata={"description": "The name of the default schema to query"})
    min_size: int = field(default=1, 
                          metadata={"description": "Minimum number of connections in the pool"})
    max_size: int = field(default=50, 
                          metadata={"description": "Maximum number of connections in the pool"})
    connect_timeout: int = field(default=60, 
                                metadata={"description": "Connection timeout in seconds"})

    def __post_init__(self):
        self.connect_string = f"host={self.host} dbname={self.db_name} user={self.user} password={self.password}"
        self.pool = None
        self.apool = None
    
    # ===== Async context manager =====
    async def __aenter__(self):
        """
        Make the class usable as an async context manager.
        This method is called when entering an async with statement.
        """
        # Initialize the async pool if needed
        if self.apool is None:
            await self.ainit_pool()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """
        Exit the async context manager.
        This method is called when exiting an async with statement.
        
        Note: We don't close the pools here - that should happen on app shutdown.
        This just ends the context.
        """
        await self.aclose()
        
    # ===== Synchronous context manager =====
    def __enter__(self):
        """
        Make the class usable as a context manager.
        This method is called when entering a with statement.
        """
        self.init_pool()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Exit the context manager.
        This method is called when exiting a with statement.
        """
        self.close()
        
    # ===== Core implementation methods =====
    def init_pool(self):
        """Initialize the connection pool."""
        if self.pool is not None:
            return
        try:
            self.pool = ConnectionPool(
                self.connect_string,
                min_size=self.min_size,
                max_size=self.max_size,
                open=True,
                kwargs={"autocommit": self.autocommit, "connect_timeout": self.connect_timeout}
            )
            self.pool.open()
            logger.info("Connection pool initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize connection pool: {e}")
            raise
        
    async def ainit_pool(self):
        """Initialize the async connection pool."""
        if self.apool is not None:
            return
        try:
            self.apool = AsyncConnectionPool(
                self.connect_string, 
                min_size=self.min_size,
                max_size=self.max_size,
                open=True,
                kwargs={"autocommit": self.autocommit, "connect_timeout": self.connect_timeout}
            )
            await self.apool.open()
            logger.info("Async connection pool initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize async connection pool: {e}")
            raise
    
    def close(self):
        """Close all connections and pools."""
        if self.pool:
            self.pool.close()
            logger.info("Connection pool closed")
    
    async def aclose(self):
        """Close all connections and pools."""
        if self.apool:
            await self.apool.close()
            logger.info("Async connection pool closed")
            
    @contextmanager
    def get_connection(self):
        """Get a connection from the pool with context manager."""
        if self.pool is None:
            self.init_pool()
        conn = None
        try:
            conn = self.pool.getconn()
            yield conn
        except Exception as e:
                logger.error(f"Error with database connection: {e}")
                raise
        finally:
            if conn:
                self.pool.putconn(conn)
                logger.info("Connection returned to pool")
    
    @asynccontextmanager
    async def get_async_connection(self):
        """Get a connection from the async pool with async context manager."""
        if self.apool is None:
            await self.ainit_pool()
            
        conn = None
        try:
            conn = await self.apool.getconn()
            yield conn
        except Exception as e:
            logger.error(f"Error with database connection: {e}")
            raise
        finally:
            if conn:
                await self.apool.putconn(conn)
                logger.info("Connection returned to pool")
    
    # ===== Core implementation methods =====
    # These contain the business logic but don't directly handle connections
    def _core_semantic_query(self,
                             display_fields: List[str],
                             table_name: str = None,
                             schema_name: str = None
                             ) -> str:
        """
        Generate a semantic query from a single table for the vector database.
        """
        table_name = table_name or self.table_name
        schema_name = schema_name or self.schema_name
        display_fields = ", ".join(display_fields)
        semantic_query_sql = load_sql("semantic_query",
                                      display_fields=display_fields,
                                      schema_table=f'"{schema_name}".{table_name}'
                                      )
        return semantic_query_sql
        
    def _core_fulltext_query(self,
                             display_fields: List[str],
                             target_fields: str | List[str],
                             fuse_for: Literal["qnode", "qbrain"],
                             table_name: str = None,
                             schema_name: str = None,
                             ) -> str:
        """
        Generate a full text query from a single table for the vector database.

        Args:
            display_fields (List[str]): The fields to return from the table
            target_field (str): The name of the table field to search in
            table_name (str): The name of the table to query
            schema_name (str): The name of the schema to query
        """
        table_name = table_name or self.table_name
        schema_name = schema_name or self.schema_name

        display_fields = ", ".join(display_fields)
        
        if isinstance(target_fields, list):
            target_fields = " || ' ' || ".join(f"COALESCE({field}::text, '')" for field in target_fields)
        
        fulltext_query_sql = load_sql("fulltext_query",
                                      table_name=f'"{schema_name}".{table_name}',
                                      display_fields=display_fields,
                                      target_fields=target_fields,
                                      fuse_for=fuse_for
                                      )
        return fulltext_query_sql
    
    def _core_rrf(self,
                  display_fields: str,
                  fulltext_target_fields: List[str],
                  table_name: str = None,
                  schema_name: str = None,
                  fuse_for: Literal["qnode", "qbrain"] = "qnode",
                  ):
        """
        Perform a rrf on the vector database.
        """
        table_name = table_name or self.table_name
        schema_name = schema_name or self.schema_name

        semantic_query_sql = self._core_semantic_query(display_fields=display_fields,
                                                       table_name=table_name,
                                                       schema_name=schema_name)
        
        fulltext_query_sql = self._core_fulltext_query(display_fields=display_fields,
                                                       target_fields=fulltext_target_fields,
                                                       table_name=table_name,
                                                       schema_name=schema_name,
                                                       fuse_for=fuse_for)
        
        rrf_query = load_sql("qnode_rrf_fusion" if fuse_for == "qnode" else "qbrain_rrf_fusion",
                             semantic_query_sql=semantic_query_sql,
                             fulltext_query_sql=fulltext_query_sql,
                             )
        return rrf_query
        
    
    # ===== Synchronous API =====
    @handle_execute_error
    def execute(self, query: str, params=None, fetch=False) -> List[Tuple] | None:
        """
        Execute a query synchronously.
        
        Args:
            query (str): SQL query to execute
            params (tuple, optional): Query parameters
            fetch (bool, optional): Whether to fetch the results
            
        Returns:
            list: A list of tuple rows of Query results
        """
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                logger.debug(f"Executing query: {query} with params: {params}")
                cur.execute(query, params)
                if fetch:
                    return cur.fetchall()

    def check_index_exists(self, index_name: str, table_name: str, schema_name: str) -> bool:
         """
         Check if an index exists (sync version).
         
         Args:
            index_name (str): The name of the index.
            table_name (str): The name of the table.
            
        Returns:
            bool: True if the index exists, False otherwise
         """
         index_exists_sql = load_sql("check_index_exists")
         result = self.execute(index_exists_sql,
                               params={
                                   "index_name": index_name,
                                   "table_name": table_name,
                                   "schema_name": schema_name
                                   },
                               fetch=True)
         return len(result[0]) > 0
     
    def check_schema_exists(self, schema_name: str) -> bool:
        """
        Check if a schema exists.
        """
        schema_exists_sql = load_sql("check_schema_exists")
        result = self.execute(schema_exists_sql,
                              params={"schema_name": schema_name},
                              fetch=True)
        return result[0][0]
    
    @using_embedding_index
    def semantic_query(self,
                       display_fields: List[str],
                       query_vector: List[float],
                       top_n: int = 10,
                       similarity_threshold: float = 0.5,
                       table_name: str = None,
                       schema_name: str = None
                       ) -> List[Tuple]:
        """
        Perform a semantic query on the vector database.
        If index_name is provided, the query will use the index.

        Args:
            display_fields (List[str]): The fields to return from the table
            query_vector (List[float]): The query vector
            top_n (int): The top n results to return
            index_name (str, optional): The name of the index used in query
            table_name (str, optional): The name of the table to query
            schema_name (str, optional): The name of the schema to query

        Returns:
            list: A list of tuple rows of Query results.
                e.g. [(field1, field2, field3, ..., score), (field1, field2, field3, ..., score), ...]
            
        Raises:
            SemanticQueryError: If the semantic query fails
            QueryError: If there's a SQL syntax error
            ConnectionError: If the database connection fails
        """
        query = self._core_semantic_query(display_fields=display_fields,
                                          table_name=table_name,
                                          schema_name=schema_name)

        results = self.execute(query,
                               {"query_vector": query_vector,
                                "top_n": top_n,
                                "similarity_threshold": similarity_threshold
                                },
                                fetch=True)
        return results
    
    def fulltext_query(self,
                       display_fields: str,
                       keywords: List[str],
                       target_fields: str | List[str],
                       top_n: int = 10,
                       table_name: str = None,
                       schema_name: str = None,
                       fuse_for: Literal["qnode", "qbrain"] = "qnode"
                       ) -> List[Tuple]:
        """
        Perform a full text query on the vector database.

        Args:
            display_fields (str): The fields to return from the table
            keywords (str): The keywords to search for. For example, ["keyword1, keyword2, keyword3"]
            target_field (str): The name of the table field to search in
            top_n (int): The top n results to return
            table_name (str): The name of the table to query
            schema_name (str): The name of the schema to query
        """
        # Convert list to OR-separated string
        keywords_string = " | ".join(f"\'{keyword}\'" for keyword in keywords)
        
        query = self._core_fulltext_query(display_fields=display_fields,
                                          target_fields=target_fields,
                                          table_name=table_name,
                                          schema_name=schema_name,
                                          fuse_for=fuse_for)
        results = self.execute(query, {"keywords": keywords_string, "top_n": top_n}, fetch=True)
        return results
    
    def _test_semantic_query(self,
                             display_fields: List[str],
                             query_vector: List[float],
                             similarity_threshold: float,
                             table_name: str,
                             schema_name: str
                             ) -> bool:
        # Try semantic search
        try:
            semantic_results = self.semantic_query(
                display_fields=display_fields,
                query_vector=query_vector,
                top_n=1,
                similarity_threshold=similarity_threshold,
                table_name=table_name,
                schema_name=schema_name
            )
            logger.debug(f"Semantic search test passed")
            return True
        except Exception as e:
            logger.debug(f"Semantic search test failed: {str(e)}")
            return False
        
    def _test_fulltext_query(self,
                             display_fields: List[str],
                             keywords: List[str],
                             fulltext_target_fields: List[str],
                             table_name: str,
                             schema_name: str,
                             fuse_for: Literal["qnode", "qbrain"] = "qnode"
                             ) -> bool:
        # Try fulltext search
        try:
            fulltext_results = self.fulltext_query(
                display_fields=display_fields,
                keywords=keywords,
                target_fields=fulltext_target_fields,
                top_n=1,
                table_name=table_name,
                schema_name=schema_name,
                fuse_for=fuse_for
            )
            logger.debug(f"Fulltext search test passed")
            return True
        except Exception as e:
            logger.debug(f"Fulltext search test failed: {str(e)}")
            return False
    
    @using_embedding_index
    def rrf(self,
            display_fields: List[str],
            query_top_n: int,
            fused_top_n: int,
            similarity_threshold: float,
            k: int,
            query_vector: List[float],
            keywords: List[str],
            fulltext_target_fields: List[str],
            table_name: str = None,
            schema_name: str = None,
            fuse_for: Literal["qnode", "qbrain"] = "qnode",
            ) -> List[Tuple]:
        """
        Perform a rrf on the vector database.

        Args:
            display_fields (List[str]): The fields to return from the table
            query_top_n (int): The top n results to return from the query (fulltext or semantic)
            fused_top_n (int): The top n results to return from the rrf
            similarity_threshold (float): The similarity threshold for the semantic query
            k (int): A constant added to the rank of each document when computing its reciprocal score.
            query_vector (List[float]): The query vector
            keywords (List[str]): The keywords to search for. For multiple keywords, use a comma to separate them (e.g. "keyword1, keyword2, keyword3")
            fulltext_target_fields (List[str]): The name of the table field to search in
            table_name (str): The name of the table to query
            schema_name (str): The name of the schema to query
            
        """
        semantic_test_passed = self._test_semantic_query(display_fields=display_fields,
                                                         query_vector=query_vector,
                                                         similarity_threshold=similarity_threshold,
                                                         table_name=table_name,
                                                         schema_name=schema_name)
        fulltext_test_passed = self._test_fulltext_query(display_fields=display_fields,
                                                         keywords=keywords,
                                                         fulltext_target_fields=fulltext_target_fields,
                                                         table_name=table_name,
                                                         schema_name=schema_name,
                                                         fuse_for=fuse_for)
        logger.info(f"Semantic search test passed: {semantic_test_passed}")
        logger.info(f"Fulltext search test passed: {fulltext_test_passed}")
        
        output_field_nums = len(display_fields)
        
        if not semantic_test_passed and fulltext_test_passed:
            logger.info(f"Performing fulltext search only")
            results = self.fulltext_query(display_fields=display_fields,
                                          keywords=keywords,
                                          target_fields=fulltext_target_fields,
                                          top_n=query_top_n,
                                          table_name=table_name,
                                          schema_name=schema_name,
                                          fuse_for=fuse_for)
            
        elif semantic_test_passed and not fulltext_test_passed:
            logger.info(f"Performing semantic search only")
            results = self.semantic_query(display_fields=display_fields,
                                          query_vector=query_vector,
                                          top_n=query_top_n,
                                          similarity_threshold=similarity_threshold,
                                          table_name=table_name,
                                          schema_name=schema_name)
            
        elif semantic_test_passed and fulltext_test_passed:
            logger.info(f"Performing hybrid search with semantic and fulltext search")
            keywords_string = " | ".join(f"\'{keyword}\'" for keyword in keywords)
            query = self._core_rrf(display_fields=display_fields,
                                fulltext_target_fields=fulltext_target_fields,
                                table_name=table_name,
                                schema_name=schema_name,
                                fuse_for=fuse_for)
            results = self.execute(query,
                                {
                                    "top_n": query_top_n,
                                    "similarity_threshold": similarity_threshold,
                                    "fused_top_n": fused_top_n,
                                    "k": k,
                                    "query_vector": query_vector,
                                    "keywords": keywords_string
                                    },
                                fetch=True)
        else:
            raise QueryError("Both semantic and fulltext search failed - unable to perform search.")
        results = [result[:output_field_nums] for result in results]
        return results
            
    
    # ===== Asynchronous API =====
    @handle_execute_error
    async def aexecute(self, query: str, params=None, fetch=False) -> List[Tuple]:
        """
        Execute a query asynchronously.
        
        Args:
            query (str): SQL query to execute
            params (tuple, optional): Query parameters
            
        Returns:
            list: A list of tuple rows of Query results
        """
        async with self.get_async_connection() as conn:
            async with conn.cursor() as acur:
                await acur.execute(query, params)
                if fetch:
                    return await acur.fetchall()

    @handle_execute_error
    async def acheck_index_exists(self, index_name, table_name) -> bool:
        """
        Check if an index exists asynchronously.
        
        Args:
            index_name (str): The name of the index.
            table_name (str): The name of the table.
            
        Returns:
            bool: True if the index exists, False otherwise
        """
        query = self._core_check_index_exists(index_name, table_name)
        result = await self.aexecute(query, fetch=True)
        return len(result[0]) > 0

    @using_embedding_index
    async def asemantic_query(self,
                              display_fields: str,
                              query_vector: List[float],
                              top_n: int = 10,
                              index_name: str = None,
                              table_name: str = None,
                              schema_name: str = None
                              ) -> List[Tuple]:
        """
        Perform a semantic query on the vector database asynchronously.
        If index_name is provided, the query will use the index.

        Args:
            display_fields (str): The fields to return from the table
            query_vector (List[float]): The query vector
            top_n (int): The top n results to return
            index_name (str, optional): The name of the index used in query
            table_name (str, optional): The name of the table to query
            schema_name (str, optional): The name of the schema to query

        Returns:
            list: A list of tuple rows of Query results.
                e.g. [(field1, field2, field3, ..., score), (field1, field2, field3, ..., score), ...]
            
        Raises:
            SemanticQueryError: If the semantic query fails
            QueryError: If there's a SQL syntax error
            ConnectionError: If the database connection fails
        """
        query = self._core_semantic_query(display_fields=display_fields,
                                    table_name=table_name,
                                    schema_name=schema_name)
        results = await self.aexecute(query, {"query_vector": query_vector, "top_n": top_n},
                                      fetch=True)
        return results
    
    async def afulltext_query(self,   
                        display_fields: str,
                        keywords: str,
                        target_field: str,
                        top_n: int = 10,
                        table_name: str = None,
                        schema_name: str = None) -> List[Tuple]:
        """
        Perform a full text query on the vector database asynchronously.

        Args:
            display_fields (str): The fields to return from the table
            keywords (str): The keywords to search for. For multiple keywords, use a comma to separate them (e.g. "keyword1, keyword2, keyword3")
            target_field (str): The name of the table field to search in
            table_name (str): The name of the table to query
            schema_name (str): The name of the schema to query
        """
        keywords = ", ".join(keywords)
        query = self._core_fulltext_query(display_fields=display_fields,
                                          target_field=target_field,
                                          table_name=table_name,
                                          schema_name=schema_name)
        results = await self.aexecute(query, {"keywords": keywords, "top_n": top_n}, fetch=True)
        return results
    
    async def arrf(self,
                    display_fields: List[str],
                    query_top_n: int,
                    fused_top_n: int,
                    similarity_threshold: float,
                    k: int,
                    query_vector: List[float],
                    keywords: List[str],
                    fulltext_target_field: str,
                    table_name: str = None,
                    schema_name: str = None
                   ) -> List[Tuple]:
        """
        Perform a rrf on the vector database asynchronously.
        """
        keywords = ", ".join(keywords)
        query = self._core_rrf(display_fields=display_fields,
                               fulltext_target_field=fulltext_target_field,
                               table_name=table_name,
                               schema_name=schema_name)
        results = await self.aexecute(query,
                               {
                                "top_n": query_top_n,
                                "similarity_threshold": similarity_threshold,
                                "fused_top_n": fused_top_n,
                                "k": k,
                                "query_vector": query_vector,
                                "keywords": keywords
                                },
                               fetch=True)
        return results
