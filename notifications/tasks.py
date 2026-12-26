from celery import shared_task
from .services import send_notice_push_sync


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_notice_push_task(self, notice_id, force=False):
    try:
        return send_notice_push_sync(notice_id, force=force)
    except Exception as exc:
        raise self.retry(exc=exc)
