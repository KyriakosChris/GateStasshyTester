"""A small in-memory stock tracker, used to exercise the quality gate on real code."""

from inventory.stock import Item, OutOfStockError, Stock

__all__ = ['Item', 'OutOfStockError', 'Stock']
