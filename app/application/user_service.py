from uuid import UUID, uuid4

from fastapi import Request


def read_or_create_user_session(request: Request) -> UUID:
    if existing_session := getattr(request.state, "session_id", None):
        return existing_session
    return uuid4()
