from app.core.exceptions import InvalidCredentialsError, UserAlreadyExistsError, UserNotFoundError
from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.users import UsersRepository


class AuthUseCase:
    def __init__(self, users_repo: UsersRepository):
        self.users_repo = users_repo

    async def register(self, email: str, password: str) -> dict:
        existing = await self.users_repo.get_by_email(email)
        if existing:
            raise UserAlreadyExistsError()
        user = await self.users_repo.create(email=email, password_hash=hash_password(password))
        return {"id": user.id, "email": user.email, "role": user.role, "created_at": user.created_at}

    async def login(self, email: str, password: str) -> dict:
        user = await self.users_repo.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError()
        token = create_access_token(sub=str(user.id), role=user.role)
        return {"access_token": token, "token_type": "bearer"}

    async def me(self, user_id: int) -> dict:
        user = await self.users_repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundError()
        return {"id": user.id, "email": user.email, "role": user.role, "created_at": user.created_at}
