"""Package catalog and promo codes (static: the demo has no admin)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Package:
    name: str
    price: int  # rupiah
    description: str


PACKAGES = [
    Package("Paket Data 10GB", 50_000, "10 GB kuota internet, berlaku 30 hari"),
    Package("Paket Roaming Asia", 35_000, "Roaming 12 negara Asia, berlaku 3 hari"),
    Package("Paket Roaming Asia 7 Hari", 60_000, "Roaming 12 negara Asia, berlaku 7 hari"),
    Package("Paket SMS 1000", 14_000, "1.000 SMS ke semua operator, berlaku 30 hari"),
]
BY_NAME = {p.name: p for p in PACKAGES}

PROMOS = {"HEMAT15": 15_000}  # code -> rupiah off the order subtotal
