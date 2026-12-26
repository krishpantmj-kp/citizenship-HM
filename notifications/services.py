import json
import logging
import threading
from django.conf import settings
from django.utils import timezone
from pywebpush import webpush, WebPushException

from .models import PushSubscription, NotificationLog

logger = logging.getLogger(__name__)


def send_notice_push_sync(notice_id, force=False):
    """Send Web Push notifications for a published notice to all active subscriptions."""
    from notices.models import Notice

    try:
        notice = Notice.objects.get(pk=notice_id)
    except Notice.DoesNotExist:
        logger.warning("Notice %s not found for push dispatch", notice_id)
        return {"sent": 0, "failed": 0, "expired": 0}

    if not force and notice.push_sent_at is not None:
        logger.info("Push already sent for Notice %s; skipping duplicate.", notice_id)
        return {"sent": 0, "failed": 0, "expired": 0, "skipped": True}

    if not settings.VAPID_PRIVATE_KEY or not settings.VAPID_PUBLIC_KEY:
        logger.warning("VAPID keys not configured; cannot send Web Push.")
        return {"sent": 0, "failed": 0, "expired": 0, "error": "VAPID keys missing"}

    subscriptions = PushSubscription.objects.filter(is_active=True)
    url = notice.get_absolute_url()
    payload = json.dumps(
        {
            "title": f"{notice.get_category_display()} Notice: {notice.title}",
            "body": (notice.short_description or "Tap to read the full notice.")[:160],
            "url": url,
            "icon": "/static/icons/icon-192.png",
            "badge": "/static/icons/favicon.png",
            "tag": f"notice-{notice.pk}",
        }
    )

    stats = {"sent": 0, "failed": 0, "expired": 0}
    vapid_claims = {"sub": settings.VAPID_ADMIN_EMAIL}

    for sub in subscriptions:
        sub_info = {
            "endpoint": sub.endpoint,
            "keys": {
                "p256dh": sub.p256dh,
                "auth": sub.auth,
            },
        }
        try:
            webpush(
                subscription_info=sub_info,
                data=payload,
                vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims=vapid_claims,
                ttl=86400,
            )
            NotificationLog.objects.create(
                notice=notice,
                subscription=sub,
                title=notice.title,
                body=notice.short_description[:160],
                url=url,
                status="sent",
            )
            if sub.failure_count:
                sub.failure_count = 0
                sub.save(update_fields=["failure_count", "updated_at"])
            stats["sent"] += 1
        except WebPushException as exc:
            status_code = getattr(getattr(exc, "response", None), "status_code", None)
            if status_code in (404, 410):
                sub.is_active = False
                sub.failure_count += 1
                sub.save(update_fields=["is_active", "failure_count", "updated_at"])
                NotificationLog.objects.create(
                    notice=notice,
                    subscription=sub,
                    title=notice.title,
                    body=notice.short_description[:160],
                    url=url,
                    status="expired",
                    error_message=str(exc)[:500],
                )
                stats["expired"] += 1
            else:
                sub.failure_count += 1
                sub.save(update_fields=["failure_count", "updated_at"])
                NotificationLog.objects.create(
                    notice=notice,
                    subscription=sub,
                    title=notice.title,
                    body=notice.short_description[:160],
                    url=url,
                    status="failed",
                    error_message=str(exc)[:500],
                )
                stats["failed"] += 1
        except Exception as exc:
            NotificationLog.objects.create(
                notice=notice,
                subscription=sub,
                title=notice.title,
                body=notice.short_description[:160],
                url=url,
                status="failed",
                error_message=str(exc)[:500],
            )
            stats["failed"] += 1

    notice.push_sent_at = timezone.now()
    notice.save(update_fields=["push_sent_at"])
    return stats


def dispatch_notice_push_async(notice_id, force=False):
    """Dispatch via Celery when CELERY_BROKER_URL is set, otherwise non-blocking thread."""
    if getattr(settings, "CELERY_BROKER_URL", ""):
        try:
            from .tasks import send_notice_push_task
            send_notice_push_task.delay(notice_id, force=force)
            return "celery"
        except Exception as exc:
            logger.warning("Celery unavailable (%s); falling back to background thread.", exc)

    thread = threading.Thread(
        target=send_notice_push_sync,
        args=(notice_id,),
        kwargs={"force": force},
        daemon=True,
    )
    thread.start()
    return "thread"
