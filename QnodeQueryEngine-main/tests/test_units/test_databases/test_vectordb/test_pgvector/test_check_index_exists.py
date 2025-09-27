"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
Tests for PGVectorDB check_index_exists functions
"""

import pytest
import psycopg
from databases.helpers.error_handling import ConnectionError, QueryError, DatabaseError


# ===== Test fixtures =====
@pytest.fixture
def index_exists_data():
    """Data for index exists tests"""
    return {
        "index_name": "test_index",
        "table_name": "test_table",
        "query": "SELECT COUNT(*) FROM pg_indexes WHERE indexname = %s AND tablename = %s",
        "params": ("test_index", "test_table"),
        "exists_result": [(1,)],  # Query result when index exists
        "not_exists_result": [(0,)],  # Query result when index doesn't exist
    }


# ===== Synchronous Tests =====
def test_check_index_exists_true(pgvector_db, mock_connection, index_exists_data):
    """Test check_index_exists returns True when index exists"""
    # Setup the mock cursor to return results indicating index exists
    _, mock_cursor = mock_connection
    mock_cursor.fetchall.return_value = index_exists_data["exists_result"]

    # Call the method
    result = pgvector_db.check_index_exists(
        index_exists_data["index_name"], index_exists_data["table_name"]
    )

    # Assert result is True
    assert result is True


def test_check_index_exists_false(pgvector_db, mock_connection, index_exists_data):
    """Test check_index_exists returns False when index doesn't exist"""
    # Setup the mock cursor to return results indicating index doesn't exist
    _, mock_cursor = mock_connection
    mock_cursor.fetchall.return_value = index_exists_data["not_exists_result"]

    # Call the method
    result = pgvector_db.check_index_exists(
        index_exists_data["index_name"], index_exists_data["table_name"]
    )

    # Assert result is False
    assert result is False


def test_check_index_exists_connection_error(pgvector_db, mocker, index_exists_data):
    """Test check_index_exists handles connection errors"""
    # Mock the connection to raise an error
    mocker.patch("psycopg.connect", side_effect=psycopg.Error("Connection failed"))

    # Test that the error is properly handled and raised
    with pytest.raises(ConnectionError) as exc_info:
        pgvector_db.check_index_exists(
            index_exists_data["index_name"], index_exists_data["table_name"]
        )
    assert "Connection failed" in str(exc_info.value)


def test_check_index_exists_query_error(
    pgvector_db, mock_connection, index_exists_data
):
    """Test check_index_exists handles query errors"""
    # Setup the mock cursor to raise an error
    _, mock_cursor = mock_connection
    mock_cursor.execute.side_effect = psycopg.ProgrammingError("Invalid SQL")

    # Test that the error is properly handled and raised
    with pytest.raises(QueryError) as exc_info:
        pgvector_db.check_index_exists(
            index_exists_data["index_name"], index_exists_data["table_name"]
        )
    assert "Invalid SQL" in str(exc_info.value)


# ===== Asynchronous Tests =====
@pytest.mark.asyncio
async def test_acheck_index_exists_true(
    pgvector_db, mock_async_connection, index_exists_data
):
    """Test acheck_index_exists returns True when index exists"""
    # Setup the mock cursor to return results indicating index exists
    _, mock_cursor = mock_async_connection
    mock_cursor.fetchall.return_value = index_exists_data["exists_result"]

    # Call the method
    result = await pgvector_db.acheck_index_exists(
        index_exists_data["index_name"], index_exists_data["table_name"]
    )

    # Assert result is True
    assert result is True


@pytest.mark.asyncio
async def test_acheck_index_exists_false(
    pgvector_db, mock_async_connection, index_exists_data
):
    """Test acheck_index_exists returns False when index doesn't exist"""
    # Setup the mock cursor to return results indicating index doesn't exist
    _, mock_cursor = mock_async_connection
    mock_cursor.fetchall.return_value = index_exists_data["not_exists_result"]

    # Call the method
    result = await pgvector_db.acheck_index_exists(
        index_exists_data["index_name"], index_exists_data["table_name"]
    )

    # Assert result is False
    assert result is False


@pytest.mark.asyncio
async def test_acheck_index_exists_connection_error(
    pgvector_db, mocker, index_exists_data
):
    """Test acheck_index_exists handles connection errors"""
    # Mock the connection to raise an error
    mocker.patch(
        "psycopg.AsyncConnection.connect",
        side_effect=psycopg.Error("Connection failed"),
    )

    # Test that the error is properly handled and raised
    with pytest.raises(ConnectionError) as exc_info:
        await pgvector_db.acheck_index_exists(
            index_exists_data["index_name"], index_exists_data["table_name"]
        )
    assert "Connection failed" in str(exc_info.value)


@pytest.mark.asyncio
async def test_acheck_index_exists_query_error(
    pgvector_db, mock_async_connection, index_exists_data
):
    """Test acheck_index_exists handles query errors"""
    # Setup the mock cursor to raise an error
    _, mock_cursor = mock_async_connection
    mock_cursor.execute.side_effect = psycopg.ProgrammingError("Invalid SQL")

    # Test that the error is properly handled and raised
    with pytest.raises(QueryError) as exc_info:
        await pgvector_db.acheck_index_exists(
            index_exists_data["index_name"], index_exists_data["table_name"]
        )
    assert "Invalid SQL" in str(exc_info.value)
