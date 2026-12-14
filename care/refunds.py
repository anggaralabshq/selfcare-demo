"""Refund rules.

A promo discount is spread over the order's items in proportion to their price. Refunding an
item gives back what the customer actually paid for it: its price minus its share of the discount.
"""
from .models import Order, OrderItem, Refund
from .sms import notify_refund


class AlreadyRefunded(Exception):
    pass


def promo_share(order: Order, item: OrderItem) -> int:
    """The part of the order discount that belongs to `item`, rounded half up to whole rupiah."""
    if not order.discount:
        return 0
    subtotal = order.subtotal
    if subtotal == 0:
        return 0
    return (2 * order.discount * item.price + subtotal) // (2 * subtotal)


def already_refunded(order: Order, item: OrderItem) -> bool:
    return Refund.objects.filter(order=order, item=item).exists()


def refund_item(order: Order, item: OrderItem) -> Refund:
    if already_refunded(order, item):
        raise AlreadyRefunded(item.name)
    refund = Refund.objects.create(order=order, item=item, amount=item.price - promo_share(order, item))
    notify_refund(order, item, refund)
    return refund
