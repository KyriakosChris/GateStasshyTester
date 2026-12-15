import pytest

from inventory import Item, OutOfStockError, Stock

PEN = Item(sku='PEN-1', name='Pen', unit_price_cents=150)
PAD = Item(sku='PAD-1', name='Notepad', unit_price_cents=400)


def test_add_accumulates_quantity() -> None:
    stock = Stock()
    stock.add(PEN, 3)
    stock.add(PEN, 4)
    assert stock.quantity('PEN-1') == 7


def test_remove_decreases_quantity() -> None:
    stock = Stock()
    stock.add(PEN, 10)
    stock.remove('PEN-1', 4)
    assert stock.quantity('PEN-1') == 6


def test_remove_more_than_on_hand_raises() -> None:
    stock = Stock()
    stock.add(PEN, 2)
    with pytest.raises(OutOfStockError, match='requested 3, only 2'):
        stock.remove('PEN-1', 3)
    assert stock.quantity('PEN-1') == 2


def test_unknown_sku_raises_key_error() -> None:
    with pytest.raises(KeyError):
        Stock().quantity('NOPE')


@pytest.mark.parametrize('quantity', [0, -1])
def test_non_positive_quantity_is_rejected(quantity: int) -> None:
    stock = Stock()
    with pytest.raises(ValueError, match='must be positive'):
        stock.add(PEN, quantity)


def test_negative_threshold_is_rejected() -> None:
    with pytest.raises(ValueError, match='must not be negative'):
        Stock(low_stock_threshold=-1)


def test_total_value_cents() -> None:
    stock = Stock()
    stock.add(PEN, 2)
    stock.add(PAD, 3)
    assert stock.total_value_cents() == 2 * 150 + 3 * 400


def test_low_stock_lists_items_at_or_below_threshold() -> None:
    stock = Stock(low_stock_threshold=3)
    stock.add(PEN, 3)
    stock.add(PAD, 10)
    assert stock.low_stock() == [PEN]
    stock.remove('PAD-1', 8)
    assert stock.low_stock() == [PAD, PEN]
