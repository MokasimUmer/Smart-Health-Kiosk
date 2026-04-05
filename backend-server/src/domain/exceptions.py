"""
Domain-level exceptions.

These are pure business-rule violations that are independent of any
framework, database, or transport layer.
"""


class DomainError(Exception):
    """Base class for all domain exceptions."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)


class InvalidStateTransitionError(DomainError):
    """Raised when an entity state-machine transition is not allowed."""

    def __init__(self, entity: str, current_state: str, target_state: str) -> None:
        super().__init__(
            f"{entity} cannot transition from '{current_state}' to '{target_state}'."
        )
        self.current_state = current_state
        self.target_state = target_state


class SubscriptionExpiredError(DomainError):
    """Raised when an action requires an active subscription that has expired."""

    def __init__(self, user_id: str) -> None:
        super().__init__(
            f"User '{user_id}' has an expired subscription. Please renew to continue."
        )


class AppointmentConflictError(DomainError):
    """Raised when an appointment overlaps with an existing one."""

    def __init__(self, existing_appointment_id: str) -> None:
        super().__init__(
            f"Time slot conflicts with existing appointment '{existing_appointment_id}'."
        )
