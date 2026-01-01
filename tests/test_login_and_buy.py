import re

import pytest

pytestmark = pytest.mark.django_db


def _otp(client, phone="081234567890"):
    r = client.post("/login", {"phone": phone})
    assert r.status_code == 200
    return re.search(r'id="demo-otp">(\d{6})<', r.content.decode()).group(1)


def test_login_shows_otp_in_demo_mode_and_signs_in(client):
    code = _otp(client)
    r = client.post("/login", {"phone": "081234567890", "otp": code})
    assert r.status_code == 302 and client.session["phone"] == "081234567890"


def test_login_wrong_otp_is_rejected(client):
    code = _otp(client)
    wrong = f"{(int(code) + 1) % 1000000:06d}"
    r = client.post("/login", {"phone": "081234567890", "otp": wrong})
    assert r.status_code == 400 and "Kode OTP salah" in r.content.decode()


def test_buy_packages_with_promo_creates_order(client):
    r = client.post("/packages/buy", {"package": ["Paket Data 10GB", "Paket SMS 1000"], "promo": "hemat15"})
    assert r.status_code == 302
    page = client.get(r["Location"]).content.decode()
    assert "Total: Rp49.000" in page


def test_login_rate_limit_is_5_per_minute_outside_demo_mode(client, settings):
    settings.DEMO_MODE = False
    for _ in range(5):
        assert client.post("/login", {"phone": "081200000002"}).status_code == 200
    assert client.post("/login", {"phone": "081200000002"}).status_code == 429


def test_login_rate_limit_is_30_per_minute_in_demo_mode(client, settings):
    settings.DEMO_MODE = True
    for _ in range(30):
        assert client.post("/login", {"phone": "081200000003"}).status_code == 200
    assert client.post("/login", {"phone": "081200000003"}).status_code == 429


def test_sms_inbox_filters_by_phone(client):
    client.post("/login", {"phone": "081200000011"})
    client.post("/login", {"phone": "081200000012"})
    everything = client.get("/sms").content.decode()
    assert "081200000011" in everything and "081200000012" in everything
    only = client.get("/sms", {"phone": "081200000011"}).content.decode()
    assert "081200000011" in only and "081200000012" not in only
    assert "Belum ada SMS" in client.get("/sms", {"phone": "081299999999"}).content.decode()
