"""Rupiah formatting, in one place."""


def dots(value) -> str:
    """12345 -> '12.345'. Anything that is not a number renders as an empty string."""
    return f"{value:,}".replace(",", ".") if isinstance(value, int) else ""


def format_rupiah(value) -> str:
    return f"Rp{dots(value)}"
