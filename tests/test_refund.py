import pytest
from refund_helpers import item_id, refund, sms_messages

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("item,amount", [("Paket SMS 1000", 11879), ("Paket Data 10GB", 42424), ("Paket Roaming Asia", 29697)])
def test_refund_with_promo(order_factory, item, amount):
    o = order_factory(["Paket Data 10GB", "Paket Roaming Asia", "Paket SMS 1000"], "HEMAT15")
    assert refund(o, item).amount == amount


def test_refund_twice_rejected(client, paid_order):  # kedua → 409, "Item sudah direfund"
    url = f"/orders/{paid_order['id']}/refund/{item_id(paid_order, 'Paket SMS 1000')}"
    assert client.post(url).status_code < 400
    second = client.post(url)
    assert second.status_code == 409
    assert "Item sudah direfund" in second.content.decode()


def test_refund_sms_contains_amount(client, paid_order):  # SMS terakhir == "Refund Rp11.879 untuk Paket SMS 1000 berhasil diproses"
    assert client.post(f"/orders/{paid_order['id']}/refund/{item_id(paid_order, 'Paket SMS 1000')}").status_code < 400
    assert sms_messages(client)[-1] == "Refund Rp11.879 untuk Paket SMS 1000 berhasil diproses"


def test_onboarding_has_four_steps_with_next(client):  # setiap /onboarding/1..3 berisi tombol "Lanjut"
    for step in (1, 2, 3):
        r = client.get(f"/onboarding/{step}")
        assert r.status_code == 200 and "Lanjut" in r.content.decode(), step
    assert client.get("/onboarding/4").status_code == 200  # the fourth and last step


def test_health(client):  # {"status":"ok"}
    r = client.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}
