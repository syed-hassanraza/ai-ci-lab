import pytest

from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_stock_to_new_item():
    stock = {}

    assert add_stock(stock, "pen", 3) == 3
    assert stock == {"pen": 3}


@pytest.mark.core
def test_add_stock_accumulates():
    stock = {"pen": 2}

    assert add_stock(stock, "pen", 4) == 6


def test_add_stock_rejects_negative_quantity():
    with pytest.raises(ValueError):
        add_stock({}, "pen", -1)


@pytest.mark.core
def test_remove_stock():
    stock = {"pen": 5}

    assert remove_stock(stock, "pen", 2) == 3


def test_remove_stock_rejects_insufficient_quantity():
    with pytest.raises(ValueError):
        remove_stock({"pen": 1}, "pen", 2)


def test_low_stock_includes_quantity_at_threshold():
    assert low_stock({"pen": 2, "book": 3, "ruler": 0}, 2) == ["pen", "ruler"]
