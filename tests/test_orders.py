import pytest

from app.orders import order_total, parse_orders


@pytest.mark.core
def test_parse_orders():
    orders = parse_orders(["1,pen,10,1.50", "2,book,2,12.00"])

    assert len(orders) == 2
    assert orders[0] == {"id": 1, "item": "pen", "qty": 10, "price": 1.5}


@pytest.mark.core
def test_order_total():
    order = parse_orders(["1,pen,10,1.50"])[0]

    assert order_total(order) == 15.0


def test_bad_line_raises():
    with pytest.raises(ValueError):
        parse_orders(["not,enough"])
