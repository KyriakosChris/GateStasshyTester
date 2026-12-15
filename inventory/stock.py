"""Stock levels for a set of items, with restocking and low-stock reporting."""

from __future__ import annotations

from dataclasses import dataclass


class OutOfStockError(Exception):
    """Raised when more units are taken than are in stock."""


@dataclass(frozen=True)
class Item:
    """A product that can be stocked.

    Attributes:
        sku: Unique stock-keeping unit code.
        name: Human-readable product name.
        unit_price_cents: Price of one unit, in cents.
    """

    sku: str
    name: str
    unit_price_cents: int


class Stock:
    """Tracks how many units of each item are on hand."""

    def __init__(self, low_stock_threshold: int = 5) -> None:
        if low_stock_threshold < 0:
            raise ValueError('low_stock_threshold must not be negative')
        self._threshold = low_stock_threshold
        self._items: dict[str, Item] = {}
        self._quantities: dict[str, int] = {}

    def add(self, item: Item, quantity: int) -> None:
        """Add units of an item, registering the item if it is new.

        Args:
            item: The item to stock.
            quantity: How many units to add; must be positive.

        Raises:
            ValueError: If quantity is not positive.
        """
        _require_positive(quantity)
        self._items[item.sku] = item
        self._quantities[item.sku] = self._quantities.get(item.sku, 0) + quantity

    def remove(self, sku: str, quantity: int) -> None:
        """Take units of an item out of stock.

        Args:
            sku: The item's stock-keeping unit code.
            quantity: How many units to take; must be positive.

        Raises:
            ValueError: If quantity is not positive.
            KeyError: If the item was never stocked.
            OutOfStockError: If fewer than quantity units are on hand.
        """
        _require_positive(quantity)
        on_hand = self.quantity(sku)
        if quantity > on_hand:
            raise OutOfStockError(f'{sku}: requested {quantity}, only {on_hand} on hand')
        self._quantities[sku] = on_hand - quantity

    def quantity(self, sku: str) -> int:
        """Return the units on hand of an item.

        Raises:
            KeyError: If the item was never stocked.
        """
        if sku not in self._quantities:
            raise KeyError(sku)
        return self._quantities[sku]

    def total_value_cents(self) -> int:
        """Return the value of everything in stock, in cents."""
        return sum(
            self._items[sku].unit_price_cents * count for sku, count in self._quantities.items()
        )

    def low_stock(self) -> list[Item]:
        """Return the items at or below the low-stock threshold, sorted by SKU."""
        return [
            self._items[sku]
            for sku in sorted(self._quantities)
            if self._quantities[sku] <= self._threshold
        ]


def _require_positive(quantity: int) -> None:
    if quantity <= 0:
        raise ValueError(f'quantity must be positive, got {quantity}')
