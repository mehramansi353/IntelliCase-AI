
class IntelliCaseError(Exception):
    """Base exception for IntelliCase AI."""


class DocumentError(IntelliCaseError):
    """Base exception for document processing errors."""


class UnsupportedFileTypeError(DocumentError):
    """Raised when the document format is unsupported."""


class DocumentReadError(DocumentError):
    """Raised when a document cannot be read."""


class EmptyDocumentError(DocumentError):
    """Raised when a document contains no readable text."""

class AIProcessingError(IntelliCaseError):
    """Base exception for AI processing failures."""


class StructuredExtractionError(AIProcessingError):
    """Raised when structured extraction fails."""

class EmailGenerationError(AIProcessingError):
    """Raised when customer email generation fails."""

class SummaryGenerationError(AIProcessingError):
    """Raised when management summary generation fails."""

class OutputGenerationError(IntelliCaseError):
    """Raised when application output cannot be generated."""