from enum import StrEnum


class ComplaintCategory(StrEnum):
    """Standardized business complaint categories."""

    CONNECTIVITY = "Connectivity"
    BILLING = "Billing"
    DELIVERY = "Delivery"
    PRODUCT_QUALITY = "Product Quality"
    REFUND = "Refund"
    CUSTOMER_SERVICE = "Customer Service"
    FRAUD = "Fraud"
    ACCOUNT_ACCESS = "Account Access"
    SOFTWARE_TECHNICAL = "Software / Technical"
    GENERAL_INQUIRY = "General Inquiry"
    OTHER = "Other"
    UNKNOWN = "Unknown"


class CaseStatus(StrEnum):
    """Standardized customer case statuses."""

    OPEN = "Open"
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    ESCALATED = "Escalated"
    RESOLVED = "Resolved"
    CLOSED = "Closed"
    UNKNOWN = "Unknown"

class ExecutionMode(StrEnum):
    SEQUENTIAL = "Sequential"
    PARALLEL = "Parallel"


class TaskStatus(StrEnum):
    SUCCESS = "Success"
    FAILED = "Failed"
    SKIPPED = "Skipped"


class ProcessingStatus(StrEnum):
    COMPLETED = "Completed"
    PARTIAL_SUCCESS = "Partial Success"
    FAILED = "Failed"