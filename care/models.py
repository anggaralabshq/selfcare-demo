from django.db import models


class Order(models.Model):
    phone = models.CharField(max_length=20)
    promo = models.CharField(max_length=20, blank=True, default="")
    discount = models.PositiveIntegerField(default=0)  # rupiah off the subtotal
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def subtotal(self) -> int:
        return sum(i.price for i in self.items.all())

    @property
    def total(self) -> int:
        return self.subtotal - self.discount


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    price = models.PositiveIntegerField()

    class Meta:
        ordering = ["id"]


class Refund(models.Model):
    order = models.ForeignKey(Order, related_name="refunds", on_delete=models.CASCADE)
    item = models.ForeignKey(OrderItem, related_name="refunds", on_delete=models.CASCADE)
    amount = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]


class SmsMessage(models.Model):
    """The stub SMS gateway: messages are stored and shown on /sms instead of being sent."""

    phone = models.CharField(max_length=20)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]


class Otp(models.Model):
    phone = models.CharField(max_length=20)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)


class LoginAttempt(models.Model):
    """One row per OTP request or verification, used for the rate limit."""

    phone = models.CharField(max_length=20, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
