from uuid import UUID, uuid4

import pytest
from fastapi import HTTPException

from app.settings import get_settings
from main import app

settings = get_settings()

COOKIE_NAME = settings.cookie.session_cookie_name

# POST /packages


def test_session_exists_in_cookies(mock_service, get_package_create_data, client):
    """Тест: если кука в запросе есть, проверяем, что в сервисе используется она"""
    existing_session = str(uuid4())

    client.cookies.set(COOKIE_NAME, existing_session)
    response = client.post("/packages", json=get_package_create_data)

    assert response.status_code == 201

    called_args = mock_service.create_package_service.call_args[0][0]
    user_session = called_args.user_session
    assert str(user_session) == existing_session


def test_session_not_in_cookies(mock_service, get_package_create_data, client):
    """
    Тест: куки в запросе нет, в ответе должна сгенерироваться новая.
    Проверяем, что в сервис ушла та же, что мы получили в ответе.
    """

    response = client.post(
        "/packages",
        json=get_package_create_data,
    )

    assert response.status_code == 201

    called_args = mock_service.create_package_service.call_args[0][0]
    user_session = called_args.user_session
    assert str(response.cookies.get(COOKIE_NAME)) == str(user_session)


# GET /packages
def test_raise_error_if_no_cookie(client):
    """
    Тест: без куки сервис вернет статус 404
    """
    response = client.get("/packages")

    assert response.status_code == 404
