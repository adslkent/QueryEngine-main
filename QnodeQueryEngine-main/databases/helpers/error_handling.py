"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
Error handling decorators for database operations
"""
import asyncio
import logging
import psycopg
from typing import Callable
from functools import wraps

logger = logging.getLogger(__name__)

class DatabaseError(Exception):
    """Base exception class for database errors."""
    pass

class ConnectionError(DatabaseError):
    """Raised when database connection fails."""
    pass

class QueryError(DatabaseError):
    """Raised when query execution fails."""
    pass

class SemanticQueryError(DatabaseError):
    """Raised when a semantic query fails."""
    pass


def handle_connection_error(func: Callable):
    """
    Decorator to handle database connection errors consistently.
    
    Args:
        func: The function to wrap
        
    Raises:
        ConnectionError: If database connection fails
    """
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except psycopg.Error as e:
            logger.error(f"Failed to connect to database: {str(e)}")
            raise ConnectionError(f"Database connection failed: {str(e)}") from e
    
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except psycopg.Error as e:
            logger.error(f"Failed to connect to database: {str(e)}")
            raise ConnectionError(f"Database connection failed: {str(e)}") from e
    
    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper

def handle_execute_error(func: Callable):
    """Decorator to handle query execution errors consistently."""
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except psycopg.ProgrammingError as e:
            logger.error(f"Query execution failed: {str(e)}")
            raise QueryError(f"Query execution failed: {str(e)}") from e
        except psycopg.Error as e:
            logger.error(f"Database error during query: {str(e)}")
            raise DatabaseError(f"Database operation failed: {str(e)}") from e
    
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except psycopg.ProgrammingError as e:
            logger.error(f"Query execution failed: {str(e)}")
            raise QueryError(f"Query execution failed: {str(e)}") from e
        except psycopg.Error as e:
            logger.error(f"Database error during query: {str(e)}")
            raise DatabaseError(f"Database operation failed: {str(e)}") from e
    
    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper

def handle_semantic_query_error(func: Callable):
    """
    Decorator to handle semantic query execution errors.
    This handles transaction management and ensures settings are restored.
    
    Args:
        func: The function to wrap
        
    Raises:
        SemanticQueryError: For errors specific to semantic queries
        QueryError: For SQL syntax errors
        DatabaseError: For other database errors
    """
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        self = args[0]  # Get instance (self)
        try:
            # Store original autocommit setting if connection exists
            original_autocommit = getattr(self.conn, 'autocommit', None) if self.conn else None
            
            # Execute the function
            return func(*args, **kwargs)
        except psycopg.ProgrammingError as e:
            logger.error(f"Semantic query execution failed: {str(e)}")
            # Roll back any active transaction
            if self.conn and not getattr(self.conn, 'autocommit', True):
                try:
                    self.conn.rollback()
                except Exception:
                    pass  # Already in error state, just continue
            raise QueryError(f"Query execution failed: {str(e)}") from e
        except psycopg.Error as e:
            logger.error(f"Database error during semantic query: {str(e)}")
            # Roll back any active transaction
            if self.conn and not getattr(self.conn, 'autocommit', True):
                try:
                    self.conn.rollback()
                except Exception:
                    pass  # Already in error state, just continue
            raise SemanticQueryError(f"Semantic query failed: {str(e)}") from e
        except Exception as e:
            logger.error(f"Unexpected error during semantic query: {str(e)}")
            # Roll back any active transaction
            if self.conn and not getattr(self.conn, 'autocommit', True):
                try:
                    self.conn.rollback()
                except Exception:
                    pass  # Already in error state, just continue
            raise SemanticQueryError(f"Semantic query failed with unexpected error: {str(e)}") from e
        finally:
            # Restore original autocommit setting if possible
            if self.conn and original_autocommit is not None:
                try:
                    self.conn.autocommit = original_autocommit
                except Exception as e:
                    logger.warning(f"Failed to restore autocommit setting: {str(e)}")
    
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        self = args[0]  # Get instance (self)
        try:
            # Store original autocommit setting if connection exists
            original_autocommit = getattr(self.aconn, 'autocommit', None) if self.aconn else None
            
            # Execute the function
            return await func(*args, **kwargs)
        except psycopg.ProgrammingError as e:
            logger.error(f"Semantic query execution failed: {str(e)}")
            # Roll back any active transaction
            if self.aconn and not getattr(self.aconn, 'autocommit', True):
                try:
                    await self.aconn.rollback()
                except Exception:
                    pass  # Already in error state, just continue
            raise QueryError(f"Query execution failed: {str(e)}") from e
        except psycopg.Error as e:
            logger.error(f"Database error during semantic query: {str(e)}")
            # Roll back any active transaction
            if self.aconn and not getattr(self.aconn, 'autocommit', True):
                try:
                    await self.aconn.rollback()
                except Exception:
                    pass  # Already in error state, just continue
            raise SemanticQueryError(f"Semantic query failed: {str(e)}") from e
        except Exception as e:
            logger.error(f"Unexpected error during semantic query: {str(e)}")
            # Roll back any active transaction
            if self.aconn and not getattr(self.aconn, 'autocommit', True):
                try:
                    await self.aconn.rollback()
                except Exception:
                    pass  # Already in error state, just continue
            raise SemanticQueryError(f"Semantic query failed with unexpected error: {str(e)}") from e
        finally:
            # Restore original autocommit setting if possible
            if self.aconn and original_autocommit is not None:
                try:
                    self.aconn.autocommit = original_autocommit
                except Exception as e:
                    logger.warning(f"Failed to restore autocommit setting: {str(e)}")
    
    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
