"""Failures the use cases report. `code` is stable for the API."""


class SourceError(Exception):
    code = "source_error"


class InvalidSourceName(SourceError):
    code = "invalid_source_name"


class InvalidSourcePath(SourceError):
    code = "invalid_source_path"


class SourceOverlap(SourceError):
    code = "source_overlap"


class ConfirmationRequired(SourceError):
    code = "confirmation_required"


class SourceNotFound(SourceError):
    code = "source_not_found"
