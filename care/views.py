import json

from django.conf import settings
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from . import login as otp_login
from .catalog import PACKAGES
from .models import Order, OrderItem, Refund, SmsMessage
from .orders import OrderError, create_order
from .refunds import AlreadyRefunded, promo_share, refund_item
from .sms import notify_refund

DEFAULT_PHONE = "081234567890"
ONBOARDING_STEPS = 4


def _phone(request) -> str:
    return request.session.get("phone", DEFAULT_PHONE)


@require_GET
def health(request):
    return JsonResponse({"status": "ok"})


def home(request):
    return redirect("packages")


@require_http_methods(["GET", "POST"])
def login(request):
    ctx = {"phone": "", "otp_sent": False, "error": ""}
    status = 200
    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
        code = request.POST.get("otp", "")
        ctx["phone"] = phone
        try:
            if not otp_login.PHONE_RE.match(phone):
                ctx["error"], status = "Nomor HP tidak valid", 400
            elif "otp" not in request.POST:
                otp = otp_login.request_otp(phone)
                ctx["otp_sent"] = True
                ctx["demo_otp"] = otp if settings.DEMO_MODE else ""
            elif otp_login.verify_otp(phone, code):
                request.session["phone"] = phone
                return redirect("packages")
            else:
                ctx.update(otp_sent=True, error="Kode OTP salah")
                status = 400
        except otp_login.TooManyAttempts:
            ctx["error"], status = "Terlalu banyak percobaan. Coba lagi dalam satu menit.", 429
    return render(request, "care/login.html", ctx, status=status)


@require_GET
def packages(request):
    return render(request, "care/packages.html", {"packages": PACKAGES, "phone": request.session.get("phone")})


@require_POST
def buy(request):
    try:
        order = create_order(_phone(request), request.POST.getlist("package"), request.POST.get("promo", "").strip().upper())
    except OrderError as e:
        return render(request, "care/packages.html", {"packages": PACKAGES, "error": str(e)}, status=400)
    return redirect("order_detail", order_id=order.id)


@require_GET
def orders(request):
    return render(request, "care/orders.html", {"orders": Order.objects.filter(phone=_phone(request)).order_by("-id")})


@require_GET
def order_detail(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    refunded = set(order.refunds.values_list("item_id", flat=True))
    return render(request, "care/order_detail.html", {"order": order, "refunded": refunded})


@require_POST
def refund(request, order_id, item_id):
    order = get_object_or_404(Order, pk=order_id)
    item = get_object_or_404(OrderItem, pk=item_id, order=order)
    try:
        refund_item(order, item)
    except AlreadyRefunded:
        return render(request, "care/refund_error.html", {"order": order, "message": "Item sudah direfund"}, status=409)
    return redirect("order_detail", order_id=order.id)


@csrf_exempt
@require_POST
def api_refund(request, order_id):
    """Partner refund API: refund one item of an order of the signed-in customer.

    Body: {"item": "<package name>"}. The refund is the price minus the promo share, as on the web page.

    200 {"status": "ok", "refund": <rupiah>}
    409 {"status": "refused", ...} when the item was already refunded
    404 for an unknown order or item
    """
    try:
        name = json.loads(request.body).get("item")
    except (ValueError, AttributeError):  # not JSON, or not an object
        return JsonResponse({"status": "refused", "error": "Body must be a JSON object"}, status=400)
    order = get_object_or_404(Order, pk=order_id, phone=_phone(request))
    item = order.items.filter(name=name).first()
    amount = item.price - promo_share(order, item)
    refund = Refund.objects.create(order=order, item=item, amount=amount)
    notify_refund(order, item, refund)
    return JsonResponse({"status": "ok", "refund": refund.amount})


@require_GET
def sms_inbox(request):
    messages = SmsMessage.objects.all()
    if phone := request.GET.get("phone", "").strip():
        messages = messages.filter(phone=phone)
    return render(request, "care/sms.html", {"messages": messages, "phone": phone})


@require_GET
def onboarding(request, step):
    if not 1 <= step <= ONBOARDING_STEPS:
        raise Http404
    return render(request, "care/onboarding.html", {"step": step, "total": ONBOARDING_STEPS, "next": step + 1, "is_last": step == ONBOARDING_STEPS})


# --- test API (SEED_API=1 only) ---------------------------------------------------------------


def _order_json(order: Order) -> dict:
    return {
        "id": order.id,
        "phone": order.phone,
        "promo": order.promo,
        "subtotal": order.subtotal,
        "discount": order.discount,
        "total": order.total,
        "items": [{"id": i.id, "name": i.name, "price": i.price} for i in order.items.all()],
        "refunds": [{"item_id": r.item_id, "amount": r.amount} for r in order.refunds.all()],
    }


@csrf_exempt
@require_POST
def api_create_order(request):
    if not settings.SEED_API:
        raise Http404
    try:
        body = json.loads(request.body or b"{}")
        order = create_order(body.get("phone") or DEFAULT_PHONE, list(body.get("items", [])), body.get("promo") or "")
    except (ValueError, TypeError) as e:  # bad JSON, or OrderError (a ValueError)
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"order_id": order.id}, status=201)


@require_GET
def api_order(request, order_id):
    if not settings.SEED_API:
        raise Http404
    return JsonResponse(_order_json(get_object_or_404(Order, pk=order_id)))
