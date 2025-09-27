"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
Fixtures for PGVector database tests
"""

import pytest
from unittest.mock import AsyncMock  # Import AsyncMock for async testing
from databases.vector_db.pgvector_db import PGVectorDB


@pytest.fixture
def db_config():
    """Database configuration for testing"""
    return {
        "host": "localhost",
        "db_name": "test_db",
        "user": "test_user",
        "password": "test_password",
        "autocommit": True,
    }


@pytest.fixture
def pgvector_db(db_config):
    """PGVectorDB instance for testing"""
    db = PGVectorDB(**db_config)
    return db


@pytest.fixture
def mock_connection(mocker):
    """Mock psycopg connection"""
    mock_conn = mocker.MagicMock()
    mock_cursor = mocker.MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mocker.patch("psycopg.connect", return_value=mock_conn)
    return mock_conn, mock_cursor


@pytest.fixture
def mock_async_connection(mocker):
    """Mock psycopg async connection"""
    # Create an AsyncMock for the connection
    mock_conn = mocker.MagicMock()
    mock_cursor = AsyncMock()  # Use AsyncMock for the cursor

    # Mock the fetch methods to return awaitable results
    mock_cursor.fetchall = AsyncMock(return_value=[])
    mock_cursor.execute = AsyncMock()  # Make execute awaitable

    # Set up the cursor context manager
    async_context = AsyncMock()
    async_context.__aenter__.return_value = mock_cursor
    mock_conn.cursor.return_value = async_context

    # Mock the connection function
    async_connect = AsyncMock(return_value=mock_conn)
    mocker.patch("psycopg.AsyncConnection.connect", side_effect=async_connect)

    return mock_conn, mock_cursor


@pytest.fixture
def sample_query():
    """Sample query and parameters for testing"""
    return {
        "query": "SELECT * FROM test_table WHERE id = %s",
        "params": (1,),
        "expected_result": [(1, "test_data")],
    }
