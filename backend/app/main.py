from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api.exceptions import request_validation_exception_handler
from app.api.v1 import router


app = FastAPI(title="AI Triage")
app.add_exception_handler(
    RequestValidationError,
    request_validation_exception_handler,
)
app.include_router(router, prefix="/api")


_default_openapi = app.openapi


def custom_openapi():
    schema = _default_openapi()
    schema["paths"]["/api/triage"]["post"]["responses"].pop("422", None)
    return schema


app.openapi = custom_openapi
