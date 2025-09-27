"""
Qiri.ai. Copyright (c) 2024. All rights reserved.

This is the entry file for the Qnode API.

This file is used to define the API endpoints for the Qnode API.
"""
import os
import logging
import logging.config
from query_engine.logging import logging_config_path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
from query_engine.data_modeling.authFields import ApiKey
from query_engine.auth.apikey_verification import verify_api_key
from query_engine.auth.apikey_manager import QnodeApiKeyManager
from query_engine.data_modeling.qnodeDataFields import QnodeOutput
from query_engine.data_modeling.qnodeDataFields import QNodeQuery
from query_engine.services.qnode_service import process_qnode_query
from query_engine.service_modules.qnode_mapper import QnodeMapper
from databases.vector_db import PGVectorDB
from query_engine.data_modeling.exceptions import NoSearchResultException

logging.config.fileConfig(logging_config_path, disable_existing_loggers=False)
logger = logging.getLogger("root")

# Define the lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
   global db_pool
   
   db_pool = PGVectorDB(
       host=os.getenv("QNODE_POSTGRESQL_HOST"),
       db_name=os.getenv("QNODE_POSTGRESQL_DB"),
       user=os.getenv("QNODE_POSTGRESQL_USER"),
       password=os.getenv("QNODE_POSTGRESQL_PASSWORD"),
       min_size=1,
       max_size=10
    )
   db_pool.init_pool()
   logger.info("Database pool initialized")
   yield
   db_pool.close()
   await db_pool.aclose()
   logger.info("Database pool closed")
   
app = FastAPI(
    title="Qnode API",
    description="API for Qiri.ai query engine",
    version="1.0.6",
    lifespan=lifespan
)

# API Key security scheme using Authorization header
security = HTTPBearer(auto_error=True)
    
@app.post("/qnode/api-key")
async def generate_api_key(api_request: ApiKey):
    """
    Generate an API key for a user.

    Args:
        api_request: ApiKey object containing user_id, expires_in_days, and never_expires

    Returns:
        API key for the user
    """
    manager = QnodeApiKeyManager(server_secret="your-server-secret-key")
    api_key = manager.generate_api_key(api_request.user_id,
                                       api_request.expires_in_days,
                                       api_request.never_expires)
    return {"api_key": api_key}

@app.post("/qnode/query/schema/{schema_name}", response_model=QnodeOutput)
async def query_by_schema(query: QNodeQuery,
                          schema_name: str,
                          api_key: str = Depends(verify_api_key)
                          ) -> QnodeOutput:
    """
    Query the Qnode by schema.

    Args:
        query: QNodeQuery object containing the query
        schema_name: The schema name to query (e.g. qnode_quantum_computing)
        api_key: The API key for the user

    Returns:
        QnodeOutput object containing the query results
    """
    logger.info(f"Querying QNode by schema: {schema_name}")
    
    # Validate schema name
    if not QnodeMapper(db_pool).schema_exists(schema_name):
        raise HTTPException(status_code=404, detail=f"QNode schema '{schema_name}' not found")

    # Process query
    return process_qnode_query(query, schema_name, db_pool)
        
@app.post("/qnode/query/unikey/{qnode_unikey}", response_model=QnodeOutput)
async def query_by_unikey(query: QNodeQuery,
                          qnode_unikey: str,
                          api_key: str = Depends(verify_api_key)
                          ) -> QnodeOutput:
    """
    Query the Qnode by its unique identifier.

    Args:
        query: QNodeQuery object containing the query
        qnode_unikey: The unikey of the Qnode (e.g. qnode-1fdc9bff62bc49bb-QC)
        api_key: The API key for the user

    Returns:
        QnodeOutput object containing the query results
    """
    logger.info(f"Querying QNode by unikey: {qnode_unikey}")
    
    # Get schema name from unikey
    schema_name = QnodeMapper(db_pool).get_schema_name(qnode_unikey)
    logger.info(f"Schema name: {schema_name}")
    if not schema_name:
        raise HTTPException(status_code=404, detail=f"QNode ID '{qnode_unikey}' not found")

    # Process query
    try:
        return process_qnode_query(query, schema_name, db_pool)
    except NoSearchResultException as e:
        raise HTTPException(status_code=404, detail=str(e))
    