import pytest

# # Register pytest-asyncio plugin
# pytest_plugins = ["pytest_asyncio"]

# # Configure asyncio for testing
# # This is the proper way to set the default fixture loop scope
# pytest_asyncio_mode = "strict"


def pytest_addoption(parser):
    parser.addoption(
        "--integration",
        action="store_true",
        default=False,
        help="run integration tests with real dependencies",
    )


def pytest_configure(config):
    config.addinivalue_line("markers", "integration: mark test as integration test")


def pytest_collection_modifyitems(config, items):
    if not config.getoption("--integration"):
        skip_integration = pytest.mark.skip(reason="need --integration option to run")
        for item in items:
            if "integration" in item.keywords:
                item.add_marker(skip_integration)


@pytest.fixture
def sample_queries():
    """Fixture providing sample queries for testing"""
    return [
        {
            "sub_query": "Which programming language is provided by the Microsoft Quantum Development Kit?",
            "intent": "Search",
            "entities": [
                "programming language",
                " Microsoft Quantum Development Kit?",
            ],
        },
        {
            "sub_query": "What is the Microsoft Quantum Development Kit, and what is its primary purpose?",
            "intent": "Search",
            "entities": [
                "Microsoft Quantum Development Kit",
                "primary purpose",
            ],
        },
    ]


@pytest.fixture
def sample_single_query():
    """Fixture providing sample queries for testing"""
    return [
        {
            "sub_query": "Which programming language is provided by the Microsoft Quantum Development Kit?",
            "intent": "Search",
            "entities": [
                "programming language",
                " Microsoft Quantum Development Kit?",
            ],
        }
    ]
