def parse_orders(lines):
    orders = []
    for line in lines:
        try:
            order_id, item, qty, price = line.split(",")
            orders.append(
                {
                    "id": int(order_id),
                    "item": item,
                    "qty": int(qty),
                    "price": float(price),
                }
            )
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Invalid order line: {line!r}") from exc
    return orders


def order_total(order):
    return round(order["qty"] * order["price"], 2)
