def add_stock(stock, item, qty):
    if qty < 0:
        raise ValueError("qty must not be negative")
    stock[item] = stock.get(item, 0) + qty
    return stock[item]


def remove_stock(stock, item, qty):
    if qty < 0:
        raise ValueError("qty must not be negative")
    if qty > stock.get(item, 0):
        raise ValueError("cannot remove more stock than is available")
    stock[item] = stock.get(item, 0) - qty
    return stock[item]


def low_stock(stock, threshold):
    return [item for item, quantity in stock.items() if quantity <= threshold]
