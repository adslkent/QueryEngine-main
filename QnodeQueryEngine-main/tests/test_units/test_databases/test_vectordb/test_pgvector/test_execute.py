"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
Tests for PGVectorDB execute functions
"""

import psycopg
import pytest
from databases.helpers.error_handling import ConnectionError, QueryError, DatabaseError


# ===== Synchronous Tests =====
def test_execute_success(pgvector_db, mock_connection, sample_query):
    """Test successful query execution"""
    _, mock_cursor = mock_connection
    mock_cursor.fetchall.return_value = sample_query["expected_result"]

    result = pgvector_db.execute(sample_query["query"], sample_query["params"])

    assert result == sample_query["expected_result"]
    mock_cursor.execute.assert_called_once_with(
        sample_query["query"], sample_query["params"]
    )


def test_execute_connection_error(pgvector_db, mocker):
    """Test handling of connection errors"""
    mocker.patch("psycopg.connect", side_effect=psycopg.Error("Connection failed"))

    with pytest.raises(ConnectionError) as exc_info:
        pgvector_db.execute("SELECT 1")
    assert "Connection failed" in str(exc_info.value)


def test_execute_query_error(pgvector_db, mock_connection):
    """Test handling of query execution errors"""
    _, mock_cursor = mock_connection
    mock_cursor.execute.side_effect = psycopg.ProgrammingError("Invalid SQL")

    with pytest.raises(QueryError) as exc_info:
        pgvector_db.execute("INVALID SQL")
    assert "Invalid SQL" in str(exc_info.value)


def test_execute_database_error(pgvector_db, mock_connection):
    """Test handling of general database errors"""
    _, mock_cursor = mock_connection
    mock_cursor.execute.side_effect = psycopg.Error("Database error")

    with pytest.raises(DatabaseError) as exc_info:
        pgvector_db.execute("SELECT 1")
    assert "Database error" in str(exc_info.value)


# ===== Asynchronous Tests =====
@pytest.mark.asyncio
async def test_aexecute_success(pgvector_db, mock_async_connection, sample_query):
    """Test successful async query execution"""
    _, mock_cursor = mock_async_connection
    mock_cursor.fetchall.return_value = sample_query["expected_result"]

    result = await pgvector_db.aexecute(sample_query["query"], sample_query["params"])

    assert result == sample_query["expected_result"]
    mock_cursor.execute.assert_called_once_with(
        sample_query["query"], sample_query["params"]
    )


@pytest.mark.asyncio
async def test_aexecute_connection_error(pgvector_db, mocker):
    """Test handling of async connection errors"""
    mocker.patch(
        "psycopg.AsyncConnection.connect",
        side_effect=psycopg.Error("Connection failed"),
    )

    with pytest.raises(ConnectionError) as exc_info:
        await pgvector_db.aexecute("SELECT 1")
    assert "Connection failed" in str(exc_info.value)


@pytest.mark.asyncio
async def test_aexecute_query_error(pgvector_db, mock_async_connection):
    """Test handling of async query execution errors"""
    _, mock_cursor = mock_async_connection
    mock_cursor.execute.side_effect = psycopg.ProgrammingError("Invalid SQL")

    with pytest.raises(QueryError) as exc_info:
        await pgvector_db.aexecute("INVALID SQL")
    assert "Invalid SQL" in str(exc_info.value)


@pytest.mark.asyncio
async def test_aexecute_database_error(pgvector_db, mock_async_connection):
    """Test handling of general async database errors"""
    _, mock_cursor = mock_async_connection
    mock_cursor.execute.side_effect = psycopg.Error("Database error")

    with pytest.raises(DatabaseError) as exc_info:
        await pgvector_db.aexecute("SELECT 1")
    assert "Database error" in str(exc_info.value)
