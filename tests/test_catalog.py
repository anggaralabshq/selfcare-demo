import pytest

from care.catalog import BY_NAME

pytestmark = pytest.mark.django_db


def test_roaming_asia_7_days_is_listed(client):
    assert BY_NAME["Paket Roaming Asia 7 Hari"].price == 60_000
    page = client.get("/packages").content.decode()
    assert "Paket Roaming Asia 7 Hari" in page and "Rp60.000" in page


def test_roaming_asia_7_days_can_be_bought_and_refunded(order_factory):
    from refund_helpers import refund

    order = order_factory(["Paket Roaming Asia 7 Hari"])
    assert refund(order, "Paket Roaming Asia 7 Hari").amount == 60_000
