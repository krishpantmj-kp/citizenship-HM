from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import PushSubscription, NotificationLog


@admin.register(PushSubscription)
class PushSubscriptionAdmin(ModelAdmin):
    list_display = ("id", "is_active", "failure_count", "created_at", "updated_at")
    list_filter = ("is_active", "created_at")
    readonly_fields = ("endpoint", "p256dh", "auth", "user_agent", "created_at", "updated_at")
    search_fields = ("endpoint", "user_agent")


@admin.register(NotificationLog)
class NotificationLogAdmin(ModelAdmin):
    list_display = ("title", "status", "notice", "sent_at")
    list_filter = ("status", "sent_at")
    search_fields = ("title", "body", "error_message")
    readonly_fields = ("notice", "subscription", "title", "body", "url", "status", "error_message", "sent_at")

    def has_add_permission(self, request):
        return False
