from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.presentation.dependencies import get_package_service
from main import app


@pytest.fixture
def mock_service():
    mock = AsyncMock()
    mock.create_package_service.return_value = uuid4()

    app.dependency_overrides[get_package_service] = lambda: mock
    yield mock
    app.dependency_overrides.pop(get_package_service, None)


@pytest.fixture
def get_package_create_data():
    return {
        "name": "Товар",
        "weight": 12.87654,
        "type": 1,
        "content_price_usd": 11.333,
    }


@pytest.fixture()
def client():
    return TestClient(app)
