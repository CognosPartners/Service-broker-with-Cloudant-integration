"""
Custom exceptions for the Service Broker
"""


class BrokerException(Exception):
    """Base exception for broker errors"""
    def __init__(self, description, status_code=500):
        self.description = description
        self.status_code = status_code
        super().__init__(self.description)


class UnauthorizedError(BrokerException):
    """401 Unauthorized"""
    def __init__(self, description='Unauthorized'):
        super().__init__(description, 401)


class BadRequestError(BrokerException):
    """400 Bad Request"""
    def __init__(self, description='Bad Request'):
        super().__init__(description, 400)


class ConflictError(BrokerException):
    """409 Conflict"""
    def __init__(self, description='Conflict'):
        super().__init__(description, 409)


class AsyncRequiredError(BrokerException):
    """422 Async Required"""
    def __init__(self, description='This service plan requires client support for asynchronous service operations.'):
        super().__init__(description, 422)


class UnprocessableEntityError(BrokerException):
    """422 Unprocessable Entity"""
    def __init__(self, description='Unprocessable Entity'):
        super().__init__(description, 422)


class NotFoundError(BrokerException):
    """404 Not Found"""
    def __init__(self, description='Not Found'):
        super().__init__(description, 404)


class GoneError(BrokerException):
    """410 Gone"""
    def __init__(self, description='Gone'):
        super().__init__(description, 410)
