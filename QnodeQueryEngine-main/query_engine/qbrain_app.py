"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import os
import logging
import logging.config
from query_engine.logging import logging_config_path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
from databases.vector_db import PGVectorDB
from query_engine.services.qbrain_service import process_qbrain_query
from query_engine.data_modeling.qbrainDataFields import QbrainOutput
from query_engine.data_modeling.qnodeDataFields import QNodeQuery

logging.config.fileConfig(logging_config_path, disable_existing_loggers=False)
logger = logging.getLogger("root")

# Define the lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
   global db_pool
   
   db_pool = PGVectorDB(
       host=os.getenv("QBRAIN_POSTGRESQL_HOST"),
       db_name=os.getenv("QBRAIN_POSTGRESQL_DB"),
       user=os.getenv("QBRAIN_POSTGRESQL_USER"),
       password=os.getenv("QBRAIN_POSTGRESQL_PASSWORD"),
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
    title="Qbrain API",
    description="API for Qiri.ai qbrain query engine",
    version="1.0.4",
    lifespan=lifespan
)

@app.post("/qbrain/query", response_model=QbrainOutput)
async def query_qbrain(query: QNodeQuery, qbrain_schema: str) -> QbrainOutput:
    # Validate schema exists
    if not db_pool.check_schema_exists(qbrain_schema):
        raise HTTPException(status_code=403, detail=f"Qbrain schema {qbrain_schema} does not exist")
    
    results =  process_qbrain_query(query, qbrain_schema, db_pool)
    if not results:
        raise HTTPException(status_code=404, detail="No results found")
    else:   
        return results