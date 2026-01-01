import pytest

pytestmark = pytest.mark.django_db


def _buy(client, phone, names):
    session = client.session
    session["phone"] = phone
    session.save()
    assert client.post("/packages/buy", {"package": names}).status_code == 302


def _export(client, q=""):
    r = client.get("/orders/export", {"q": q})
    assert r.status_code == 302
    return client.get(r["Location"])


def test_export_lists_only_my_packages(client):
    _buy(client, "081200000021", ["Paket SMS 1000"])
    _buy(client, "081200000022", ["Paket Data 10GB", "Paket Roaming Asia"])
    r = _export(client)
    assert r.status_code == 200 and r["Content-Type"].startswith("text/csv")
    body = r.content.decode()
    assert "Paket Data 10GB,50000" in body and "Paket Roaming Asia,35000" in body and "SMS" not in body


def test_export_filters_by_package_name(client):
    _buy(client, "081200000023", ["Paket Data 10GB", "Paket Roaming Asia"])
    body = _export(client, "Roaming").content.decode()
    assert "Paket Roaming Asia" in body and "Paket Data" not in body


def test_export_link_needs_a_valid_token(client):
    assert client.get("/orders/export.csv", {"token": "nope"}).status_code == 403
