"""Custom exception classes for the blog system."""

from fastapi import HTTPException, status


class BlogException(HTTPException):
    """Base exception for blog system."""
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=status_code, detail=detail)


class NotFoundException(BlogException):
    """Resource not found."""
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(detail=detail, status_code=status.HTTP_404_NOT_FOUND)


class UnauthorizedException(BlogException):
    """Authentication required or failed."""
    def __init__(self, detail: str = "Not authenticated", headers: dict | None = None):
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)
        if headers:
            self.headers = dict(headers)


class ForbiddenException(BlogException):
    """Insufficient permissions."""
    def __init__(self, detail: str = "Forbidden"):
        super().__init__(detail=detail, status_code=status.HTTP_403_FORBIDDEN)


class BadRequestException(BlogException):
    """Bad request."""
    def __init__(self, detail: str = "Bad request"):
        super().__init__(detail=detail, status_code=status.HTTP_400_BAD_REQUEST)


class ConflictException(BlogException):
    """Resource conflict (e.g., duplicate)."""
    def __init__(self, detail: str = "Resource already exists"):
        super().__init__(detail=detail, status_code=status.HTTP_409_CONFLICT)