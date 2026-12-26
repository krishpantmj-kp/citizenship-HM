from academics.models import Program
from notices.models import Notice, AdmissionInquiry
from notifications.models import PushSubscription, NotificationLog
from core.models import ContactMessage, ActivityLog


def dashboard_callback(request, context):
    published_notices = Notice.objects.filter(status="published").count()
    total_courses = Program.objects.count()
    admission_inquiries = AdmissionInquiry.objects.count()
    new_inquiries = AdmissionInquiry.objects.filter(status="new").count()
    contact_messages = ContactMessage.objects.filter(status="new").count()
    active_subscriptions = PushSubscription.objects.filter(is_active=True).count()
    sent_notifications = NotificationLog.objects.filter(status="sent").count()
    failed_notifications = NotificationLog.objects.filter(status="failed").count()

    context.update(
        {
            "kpi_cards": [
                {
                    "title": "Published Notices",
                    "value": published_notices,
                    "description": "Live announcements",
                },
                {
                    "title": "Academic Programs",
                    "value": total_courses,
                    "description": "Active & draft courses",
                },
                {
                    "title": "Admission Inquiries",
                    "value": admission_inquiries,
                    "description": f"{new_inquiries} new pending",
                },
                {
                    "title": "Active Push Devices",
                    "value": active_subscriptions,
                    "description": f"{sent_notifications} sent / {failed_notifications} failed",
                },
                {
                    "title": "Unread Messages",
                    "value": contact_messages,
                    "description": "Contact form inbox",
                },
            ],
            "recent_activity": ActivityLog.objects.select_related("user")[:10],
            "recent_inquiries": AdmissionInquiry.objects.select_related("interested_program")[:6],
            "recent_notices": Notice.objects.all()[:6],
        }
    )
    return context
