from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler as default_validation_handler
from fastapi.responses import JSONResponse

from app.api.models import TriageInvalidInputResponse


async def request_validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
) -> JSONResponse:
    route = request.scope.get("route")
    if request.method != "POST" or getattr(route, "path", None) != "/api/triage":
        return await default_validation_handler(request, exc)

    response = TriageInvalidInputResponse()

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=response.model_dump(mode="json"),
    )
