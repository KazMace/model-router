"""Plain data records."""
from dataclasses import dataclass


@dataclass
class Item:
    sku: str
    name: str
    qty: int


@dataclass
class Reservation:
    id: str
    sku: str
    qty: int
    start: int
    end: int
    status: str = "active"

    @property
    def active(self):
        return self.status == "active"
