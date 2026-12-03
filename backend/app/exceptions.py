class AppError(Exception):
    pass

class HandlerError(AppError):
    pass

class ProviderError(HandlerError):
    """Model provider failed."""


class HandlerTimeoutError(HandlerError):
    pass

class HandlerResponseError(HandlerError):
    pass

class ResponseValidationError(AppError):
    pass

class UnexpectedPipelineError(AppError):
    pass
