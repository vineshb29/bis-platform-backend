from fastapi import APIRouter

from app.controllers import authentication
from app.schemas import AuthResponse, UserResponse

router = APIRouter()
router.add_api_route(
    "/auth/signup",
    authentication.signup,
    methods=["POST"],
    response_model=AuthResponse,
    status_code=201,
    tags=["authentication"],
)
router.add_api_route(
    "/auth/login",
    authentication.login,
    methods=["POST"],
    response_model=AuthResponse,
    status_code=200,
    tags=["authentication"],
)
router.add_api_route(
    "/auth/me",
    authentication.me,
    methods=["GET"],
    response_model=UserResponse,
    status_code=200,
    tags=["authentication"],
)
