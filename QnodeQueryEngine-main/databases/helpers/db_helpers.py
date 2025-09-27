"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
Error handling decorators for database operations
"""
import asyncio
from typing import Callable
from functools import wraps

def using_embedding_index(func: Callable):
    """
    Decorator to check if the database is using an embedding index.
    """
    @wraps(func)
    def sync_wrapper(self, *args, **kwargs):
        index_name = kwargs.get('index_name')
        table_name = kwargs.get('table_name') or self.table_name
        schema_name = kwargs.get('schema_name') or self.schema_name

        # Check if we need to use an index
        use_index = index_name and self.check_index_exists(
            index_name=index_name,
            table_name=table_name,
            schema_name=schema_name
        )
        if self.pool is None:
            self.init_pool()
        conn = None
        original_autocommit = None
        
        try:
            if use_index:
                conn = self.pool.getconn()
                original_autocommit = conn.autocommit
                # Temporarily disable autocommit to create a transaction
                conn.autocommit = False
                # Disable s equential scan to force index usage
                self.execute("SET LOCAL enable_seqscan = off;")
            
            result = func(self, *args, **kwargs)
        except Exception as e:
            if conn:
                conn.rollback()  # Rollback on error
            raise
        finally:
            if conn:
                conn.commit()
                # Restore original autocommit setting
                if not original_autocommit:
                    conn.autocommit = original_autocommit

        return result
    
    @wraps(func)
    async def async_wrapper(self, *args, **kwargs):
        index_name = kwargs.get('index_name')
        table_name = kwargs.get('table_name') or self.table_name
        schema_name = kwargs.get('schema_name') or self.schema_name

        original_autocommit = self.aconn.autocommit
        # Check if we need to use an index
        use_index = index_name and await self.acheck_index_exists(
            index_name=index_name,
            table_name=table_name,
            schema_name=schema_name
        )
        if use_index:
            # Temporarily disable autocommit to create a transaction
            self.aconn.autocommit = False
            # Disable sequential scan to force index usage
            await self.aexecute("SET LOCAL enable_seqscan = off;")
        
        result = await func(self, *args, **kwargs)

        self.aconn.commit()
        # Restore original autocommit setting
        self.aconn.autocommit = original_autocommit

        return result
    
    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
