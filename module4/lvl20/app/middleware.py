import logging
import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


logger = logging.getLogger(__name__)


class RequestLogMiddleware(BaseHTTPMiddleware):
    
    async def dispatch(self, request: Request, call_next):
            start = time.perf_counter()
            response = await call_next(request)
            duration = time.perf_counter() - start
            
            logger.info(f"{request.method} {request.url.path} {response.status_code} {duration:.3f} с")
            return response