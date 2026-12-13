from __future__ import annotations

import sqlite3
import uuid
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from loguru import logger

from app.handlers.accounts import AccountHandler
from app.runtime import ApiRuntime, get_runtime
from app.schemas import AuthResponse, LoginRequest, SignupRequest, UserResponse
from app.utils.security import hash_password, issue_token, read_token, verify_password
from app.utils.timestamps import now

TOKEN_LIFETIME = 86400
bearer_authentication = HTTPBearer(
    auto_error=False,
    scheme_name="BearerAuth",
    description="Paste the access_token returned by signup or login.",
)


def current_user(
    runtime: Annotated[ApiRuntime, Depends(get_runtime)],
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer_authentication)
    ],
) -> UserResponse:
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Bearer token required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = read_token(credentials.credentials, runtime.settings.secret)
    if not user_id:
        logger.warning("Authentication rejected: invalid or expired token")
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = AccountHandler(runtime.database).get_by_id(user_id)
    if user is None:
        logger.warning("Authentication rejected: account no longer exists")
        raise HTTPException(
            status_code=401,
            detail="User no longer exists",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return UserResponse.model_validate(dict(user))


def auth_response(user: UserResponse, secret: str) -> AuthResponse:
    return AuthResponse(
        access_token=issue_token(user.id, secret, TOKEN_LIFETIME),
        expires_in=TOKEN_LIFETIME,
        user=user,
    )


def signup(
    body: SignupRequest, runtime: Annotated[ApiRuntime, Depends(get_runtime)]
) -> AuthResponse:
    user = UserResponse(
        id=f"user_{uuid.uuid4().hex}",
        email=str(body.email).lower(),
        full_name=body.full_name.strip(),
        created_at=now(),
    )
    if not user.full_name:
        raise HTTPException(status_code=422, detail="full_name must not be blank")
    try:
        AccountHandler(runtime.database).create_account(
            user, hash_password(body.password)
        )
    except sqlite3.IntegrityError as error:
        logger.warning("Signup rejected: account conflicts with an existing record")
        raise HTTPException(
            status_code=409, detail="An account with this email already exists"
        ) from error
    logger.info("Platform account created: {}", user.id)
    return auth_response(user, runtime.settings.secret)


def login(
    body: LoginRequest, runtime: Annotated[ApiRuntime, Depends(get_runtime)]
) -> AuthResponse:
    row = AccountHandler(runtime.database).get_by_email(str(body.email).lower())
    if row is None or not verify_password(body.password, row["password_hash"]):
        logger.warning("Login rejected: invalid credentials")
        raise HTTPException(status_code=401, detail="Invalid email or password")
    user = UserResponse(
        id=row["id"],
        email=row["email"],
        full_name=row["full_name"],
        created_at=row["created_at"],
    )
    logger.info("User signed in: {}", user.id)
    return auth_response(user, runtime.settings.secret)


def me(user: Annotated[UserResponse, Depends(current_user)]) -> UserResponse:
    return user
