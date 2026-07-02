from fastapi import HTTPException


class BaseHTTPException(HTTPException):
    pass


class UserAlreadyExistsError(BaseHTTPException):
    def __init__(self, detail: str = "User already exists"):
        super().__init__(status_code=409, detail=detail)


class InvalidCredentialsError(BaseHTTPException):
    def __init__(self, detail: str = "Invalid credentials"):
        super().__init__(status_code=401, detail=detail)


class InvalidTokenError(BaseHTTPException):
    def __init__(self, detail: str = "Invalid token"):
        super().__init__(status_code=401, detail=detail)


class TokenExpiredError(BaseHTTPException):
    def __init__(self, detail: str = "Token has expired"):
        super().__init__(status_code=401, detail=detail)


class UserNotFoundError(BaseHTTPException):
    def __init__(self, detail: str = "User not found"):
        super().__init__(status_code=404, detail=detail)


class PermissionDeniedError(BaseHTTPException):
    def __init__(self, detail: str = "Permission denied"):
        super().__init__(status_code=403, detail=detail)
