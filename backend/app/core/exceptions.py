import logging
from typing import Any, Dict, Optional
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger("app.exceptions")


class DomainException(Exception):
    """
    Base class for application domain exceptions.
    Separates domain logic failures from infrastructure-level errors.
    """
    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[Any] = None
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}


class EntityNotFoundException(DomainException):
    """
    Raised when a requested database entity or resource is not found.
    """
    def __init__(self, message: str, details: Optional[Any] = None):
        super().__init__(
            message=message,
            code="ENTITY_NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND,
            details=details
        )


class ValidationException(DomainException):
    """
    Raised when business rules or data constraints are violated.
    """
    def __init__(self, message: str, details: Optional[Any] = None):
        super().__init__(
            message=message,
            code="VALIDATION_FAILED",
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details
        )


class AuthenticationException(DomainException):
    """
    Raised when login, token, or permission issues occur.
    """
    def __init__(self, message: str, details: Optional[Any] = None):
        super().__init__(
            message=message,
            code="AUTHENTICATION_FAILED",
            status_code=status.HTTP_401_UNAUTHORIZED,
            details=details
        )


def register_exception_handlers(app: FastAPI) -> None:
    """
    Registers custom exception handlers globally with the FastAPI application.
    """

    @app.exception_handler(DomainException)
    async def domain_exception_handler(request: Request, exc: DomainException) -> JSONResponse:
        logger.warning(
            f"Domain Exception occurred: {exc.code} - {exc.message}",
            extra={"code": exc.code, "details": exc.details}
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "status": "error",
                "code": exc.code,
                "message": exc.message,
                "details": exc.details
            }
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        logger.warning(
            "Pydantic Validation failed for request path %s",
            request.url.path,
            extra={"errors": exc.errors()}
        )
        # Simplify validation error formatting
        errors_summary = [
            {"field": " -> ".join(map(str, err["loc"])), "message": err["msg"]}
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "status": "error",
                "code": "REQUEST_VALIDATION_FAILED",
                "message": "The request format is invalid.",
                "details": errors_summary
            }
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "An unexpected error occurred during request handling",
            exc_info=exc
        )
        # Avoid leaking internal system traces to clients in production
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "code": "UNEXPECTED_SYSTEM_ERROR",
                "message": "An internal system error occurred. Please contact the administrator.",
                "details": {}
            }
        )
