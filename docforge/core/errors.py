class ValidationError(Exception):
    code = "INPUT"


class ResourceLimitError(ValidationError):
    code = "LIMIT"


class UnsupportedDocumentError(ValidationError):
    code = "FORMAT"


class WrongPasswordError(ValidationError):
    code = "PASSWORD"


class ProcessingTimeoutError(ResourceLimitError):
    code = "TIME"


class BusyError(ResourceLimitError):
    code = "BUSY"


def require(condition, action="Check the file structure or export a fresh CSV."):
    if not condition:
        raise ValidationError(action)


def limit(condition):
    if not condition:
        raise ResourceLimitError(
            "Split the batch or reduce rows, columns and file sizes."
        )
