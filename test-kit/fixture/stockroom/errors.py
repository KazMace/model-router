"""Exception types used across the package."""


class StockroomError(Exception):
    """Base class for all package errors."""


class InsufficientStock(StockroomError):
    """Raised when a request needs more units than are free in the window."""


class UnknownReservation(StockroomError):
    """Raised when a reservation id is not known to the store."""


class UnknownSku(StockroomError):
    """Raised when a SKU has not been added to the inventory."""


class InvalidWindow(StockroomError, ValueError):
    """Raised for a time window that is empty, reversed or not a valid change."""
