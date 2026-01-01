"""Fixtures for the selfcare-demo app tests. Everything goes through the documented HTTP surface:

    POST /api/test/orders   {"items": [names], "promo": "HEMAT15"}  -> {"order_id": n}   (only with SEED_API=1)
    GET  /api/orders/<id>   -> {"id": n, "items": [{"id", "name", "price"}], "refunds": [{"item_id", "amount"}], ...}
    POST /orders/<id>/refund/<item_id>
    GET  /sms[?phone=<msisdn>]  (stub SMS inbox, newest message last; ?phone= lists only that phone)
"""
import json
import os

os.environ.setdefault("SEED_API", "1")
os.environ.setdefault("DEMO_MODE", "1")

import pytest  # noqa: E402

THREE_ITEMS = ["Paket Data 10GB", "Paket Roaming Asia", "Paket SMS 1000"]


@pytest.fixture
def order_factory(db):
    from django.test import Client

    def make(items, promo=None):
        body = {"items": list(items)}
        if promo:
            body["promo"] = promo
        c = Client()
        r = c.post("/api/test/orders", data=json.dumps(body), content_type="application/json")
        assert r.status_code in (200, 201), r.content
        return c.get(f"/api/orders/{r.json()['order_id']}").json()

    return make


@pytest.fixture
def paid_order(order_factory):
    """Three packages with promo HEMAT15 (Rp15.000 off a Rp99.000 subtotal)."""
    return order_factory(THREE_ITEMS, "HEMAT15")

