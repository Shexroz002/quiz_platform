from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        user_type = get_user_type_from_request(request)

        limiter = RATE_LIMITERS.get(user_type)
        if not limiter:
            return await call_next(request)

        identifier = get_identifier(request, user_type)

        allowed = await limiter.is_allowed(identifier)
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests"},
            )

        return await call_next(request)