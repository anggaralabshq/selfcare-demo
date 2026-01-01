import json

import pytest

pytestmark = pytest.mark.django_db


def test_refund_api_returns_the_amount_paid(client, paid_order):
    url = f"/api/orders/{paid_order['id']}/refunds"
    r = client.post(url, data=json.dumps({"item": "Paket SMS 1000"}), content_type="application/json")
    assert r.status_code == 200 and r.json() == {"status": "ok", "refund": 11879}
