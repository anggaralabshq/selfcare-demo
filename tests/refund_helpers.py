import re
from types import SimpleNamespace

from django.test import Client


def item_id(order, name):
    return next(i["id"] for i in order["items"] if i["name"] == name)


def refund(order, item_name, client=None):
    """POST the refund for one item; return its HTTP response and the amount recorded on the order."""
    c = client or Client()
    r = c.post(f"/orders/{order['id']}/refund/{item_id(order, item_name)}")
    refunds = c.get(f"/api/orders/{order['id']}").json()["refunds"]
    return SimpleNamespace(response=r, amount=refunds[-1]["amount"] if refunds else None)


def sms_messages(client):
    """Refund messages in the SMS inbox page, oldest first."""
    html = client.get("/sms").content.decode()
    return re.findall(r"Refund Rp[\d.]* ?untuk [^<\n]+? berhasil diproses", html)
