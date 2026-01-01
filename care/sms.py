"""Stub SMS gateway: messages are rendered from templates/sms/*.txt and stored for the /sms inbox."""
from django.template.loader import render_to_string

from .models import SmsMessage


def send_sms(phone: str, template: str, **context) -> SmsMessage:
    body = render_to_string(f"sms/{template}.txt", context).strip()
    return SmsMessage.objects.create(phone=phone, body=body)


def notify_refund(order, item, refund) -> SmsMessage:
    return send_sms(order.phone, "refund", amount=refund.amount, item=item.name)
