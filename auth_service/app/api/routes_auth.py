from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.schemas.auth import RegisterRequest, TokenResponse
from app.schemas.user import UserPublic
from app.usecases.auth import AuthUseCase
from app.api.deps import get_auth_uc, get_current_user_id

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserPublic)
async def register(body: RegisterRequest, auth_uc: AuthUseCase = Depends(get_auth_uc)):
    result = await auth_uc.register(email=body.email, password=body.password)
    return result


@router.post("/login", response_model=TokenResponse)
async def login(form: OAuth2PasswordRequestForm = Depends(), auth_uc: AuthUseCase = Depends(get_auth_uc)):
    result = await auth_uc.login(email=form.username, password=form.password)
    return TokenResponse(**result)


@router.get("/me", response_model=UserPublic)
async def me(user_id: int = Depends(get_current_user_id), auth_uc: AuthUseCase = Depends(get_auth_uc)):
    return await auth_uc.me(user_id=user_id)
