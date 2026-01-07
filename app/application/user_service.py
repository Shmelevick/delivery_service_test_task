from uuid import UUID, uuid4

from fastapi import Request, Response
from loguru import logger

from app.settings import get_settings

settings = get_settings()

COOKIE_NAME = settings.cookie.session_cookie_name


def get_session_id_or_none(request: Request) -> UUID | None:
    if (session_val := request.cookies.get(COOKIE_NAME)) is None:
        logger.debug("Куки нет")
        return None

    try:
        res = UUID(session_val)
        logger.success("Значение в куки: {}", res)
        return res
    except (ValueError, SyntaxError, AttributeError) as e:
        logger.warning(
            "Ошибка с кукой пользователя! Кука: {} Ошибка: {}", session_val, e
        )
    except TypeError as e:
        logger.error(
            "Ошибка типа: {}. Кука: {}, type: {}",
            e,
            request.cookies,
            type(session_val),
        )


def get_or_create_session_id(request: Request, response: Response) -> UUID:
    """
    Зависимость, которая достает ID сессии из кук или создает и добавляет новую.
    """
    max_age = settings.cookie.max_age
    # logger.debug("Куки: имя - {}, свежесть: {}", cookie_name, max_age) #TODO удалить

    if session_id := get_session_id_or_none(request):
        return session_id

    new_session_id = uuid4()

    response.set_cookie(
        key=COOKIE_NAME,
        value=str(new_session_id),
        max_age=max_age,
        httponly=True,
        samesite="lax",
    )

    return new_session_id
