"""JWT helpers and Bearer auth (shared by server and feature routers)."""

import os
from datetime import datetime, timedelta, timezone
from functools import wraps
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from models import User

JWT_SECRET = os.getenv("JWT_SECRET", "change-me-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRES_MINUTES = int(os.getenv("JWT_EXPIRES_MINUTES", "60"))

security_bearer = HTTPBearer(auto_error=True)


def create_access_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "iat": now,
        "exp": now + timedelta(minutes=JWT_EXPIRES_MINUTES),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired token") from exc


def require_bearer_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security_bearer)],
) -> dict:
    claims = decode_access_token(credentials.credentials)
    request.state.user_id = int(claims["sub"])
    request.state.user_email = claims.get("email")
    return claims


def secured(route_handler):
    @wraps(route_handler)
    def wrapper(*args, **kwargs):
        request = kwargs.get("request")
        if request is None:
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break

        if request is None:
            raise HTTPException(status_code=401, detail="Missing request context")

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Missing bearer token")

        token = auth_header.split(" ", 1)[1].strip()
        claims = decode_access_token(token)
        request.state.user_id = int(claims["sub"])
        request.state.user_email = claims.get("email")
        return route_handler(*args, **kwargs)

    return wrapper
