"""Creating orders, shared by the buy form and the test-order API."""
from .catalog import BY_NAME, PROMOS
from .models import Order, OrderItem


class OrderError(ValueError):
    pass


def create_order(phone: str, names: list[str], promo: str = "") -> Order:
    if not names:
        raise OrderError("Pilih minimal satu paket")
    unknown = [n for n in names if n not in BY_NAME]
    if unknown:
        raise OrderError(f"Paket tidak dikenal: {', '.join(unknown)}")
    if promo and promo not in PROMOS:
        raise OrderError(f"Kode promo tidak dikenal: {promo}")
    subtotal = sum(BY_NAME[n].price for n in names)
    order = Order.objects.create(phone=phone, promo=promo, discount=min(PROMOS.get(promo, 0), subtotal))
    OrderItem.objects.bulk_create(OrderItem(order=order, name=n, price=BY_NAME[n].price) for n in names)
    return order
