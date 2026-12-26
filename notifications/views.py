import json
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from .models import PushSubscription


@require_GET
def vapid_public_key(request):
    return JsonResponse({"publicKey": settings.VAPID_PUBLIC_KEY})


@csrf_exempt
@require_POST
def subscribe(request):
    try:
        data = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON payload"}, status=400)

    endpoint = data.get("endpoint")
    keys = data.get("keys") or {}
    p256dh = keys.get("p256dh")
    auth = keys.get("auth")

    if not endpoint or not p256dh or not auth:
        return JsonResponse({"error": "Missing subscription fields"}, status=400)

    user_agent = request.META.get("HTTP_USER_AGENT", "")[:500]
    sub, created = PushSubscription.objects.update_or_create(
        endpoint=endpoint,
        defaults={
            "p256dh": p256dh,
            "auth": auth,
            "user_agent": user_agent,
            "is_active": True,
            "failure_count": 0,
        },
    )
    return JsonResponse(
        {"status": "subscribed", "created": created, "id": sub.pk},
        status=201 if created else 200,
    )


@csrf_exempt
@require_POST
def unsubscribe(request):
    try:
        data = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON payload"}, status=400)

    endpoint = data.get("endpoint")
    if not endpoint:
        return JsonResponse({"error": "Missing endpoint"}, status=400)

    updated = PushSubscription.objects.filter(endpoint=endpoint).update(is_active=False)
    return JsonResponse({"status": "unsubscribed", "updated": updated})
