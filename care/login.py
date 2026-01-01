"""OTP login with a small rate limit."""
import random
import re
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import LoginAttempt, Otp
from .sms import send_sms

PHONE_RE = re.compile(r"^08\d{8,11}$")
MAX_ATTEMPTS = 5  # per phone, per minute
DEMO_MAX_ATTEMPTS = 30  # DEMO_MODE=1: step packs of several devices/scenarios share the app
OTP_TTL = timedelta(minutes=5)


class TooManyAttempts(Exception):
    pass


def max_attempts() -> int:
    return DEMO_MAX_ATTEMPTS if settings.DEMO_MODE else MAX_ATTEMPTS


def _register_attempt(phone: str) -> None:
    since = timezone.now() - timedelta(minutes=1)
    if LoginAttempt.objects.filter(phone=phone, created_at__gte=since).count() >= max_attempts():
        raise TooManyAttempts(phone)
    LoginAttempt.objects.create(phone=phone)


def request_otp(phone: str) -> str:
    _register_attempt(phone)
    code = f"{random.randint(0, 999999):06d}"
    Otp.objects.create(phone=phone, code=code)
    send_sms(phone, "otp", code=code)
    return code


def verify_otp(phone: str, code: str) -> bool:
    _register_attempt(phone)
    latest = Otp.objects.filter(phone=phone, created_at__gte=timezone.now() - OTP_TTL).order_by("-id").first()
    return latest is not None and latest.code == code.strip()
