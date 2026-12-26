import csv
from django.contrib import admin, messages
from django.http import HttpResponse
from unfold.admin import ModelAdmin, TabularInline

from notifications.services import dispatch_notice_push_async
from core.models import ActivityLog
from .models import (
    Notice,
    Event,
    GalleryAlbum,
    GalleryImage,
    VideoItem,
    AdmissionInquiry,
)


@admin.register(Notice)
class NoticeAdmin(ModelAdmin):
    list_display = (
        "title",
        "category",
        "priority",
        "status",
        "is_pinned",
        "send_push_notification",
        "push_sent_at",
        "published_at",
    )
    list_filter = ("status", "category", "priority", "is_pinned", "send_push_notification")
    search_fields = ("title", "short_description", "content")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("push_sent_at", "created_at", "updated_at")
    actions = ["send_push_now", "mark_published", "mark_archived"]
    fieldsets = (
        ("Notice Content", {"fields": ("title", "slug", "category", "priority", "short_description", "content")}),
        ("Media & Attachments", {"fields": ("featured_image", "pdf_attachment")}),
        ("Publishing Schedule", {"fields": ("status", "is_pinned", "published_at", "expires_at")}),
        ("Web Push Notification", {"fields": ("send_push_notification", "push_sent_at")}),
        ("SEO Metadata", {"fields": ("meta_title", "meta_description")}),
    )

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        ActivityLog.objects.create(
            user=request.user,
            action="Updated Notice" if change else "Created Notice",
            target=obj.title,
            details=f"Status: {obj.status}, Push Enabled: {obj.send_push_notification}",
        )
        # Automatically dispatch Web Push notification when published and not yet sent
        if obj.status == "published" and obj.send_push_notification and not obj.push_sent_at:
            mode = dispatch_notice_push_async(obj.pk, force=False)
            self.message_user(
                request,
                f"Notice published! Automatic Web Push queued via {mode}.",
                level=messages.SUCCESS,
            )

    @admin.action(description="Send Web Push notification now (selected notices)")
    def send_push_now(self, request, queryset):
        count = 0
        for notice in queryset:
            if notice.status == "published":
                dispatch_notice_push_async(notice.pk, force=True)
                count += 1
        self.message_user(
            request,
            f"Queued Web Push notification for {count} published notice(s).",
            level=messages.SUCCESS,
        )

    @admin.action(description="Publish selected notices")
    def mark_published(self, request, queryset):
        updated = queryset.update(status="published")
        for notice in queryset:
            if notice.send_push_notification and not notice.push_sent_at:
                dispatch_notice_push_async(notice.pk, force=False)
        self.message_user(request, f"{updated} notice(s) published.", level=messages.SUCCESS)

    @admin.action(description="Archive selected notices")
    def mark_archived(self, request, queryset):
        updated = queryset.update(status="archived")
        self.message_user(request, f"{updated} notice(s) archived.", level=messages.INFO)


@admin.register(Event)
class EventAdmin(ModelAdmin):
    list_display = ("title", "event_date", "location", "is_published")
    list_filter = ("is_published", "event_date")
    search_fields = ("title", "description", "location")
    prepopulated_fields = {"slug": ("title",)}


class GalleryImageInline(TabularInline):
    model = GalleryImage
    extra = 1


@admin.register(GalleryAlbum)
class GalleryAlbumAdmin(ModelAdmin):
    list_display = ("title", "category", "created_at")
    list_filter = ("category",)
    search_fields = ("title", "description")
    inlines = [GalleryImageInline]


@admin.register(GalleryImage)
class GalleryImageAdmin(ModelAdmin):
    list_display = ("title", "album", "uploaded_at")
    list_filter = ("album",)
    search_fields = ("title", "caption")


@admin.register(VideoItem)
class VideoItemAdmin(ModelAdmin):
    list_display = ("title", "video_url", "is_published", "created_at")
    list_filter = ("is_published",)
    search_fields = ("title", "description")


@admin.register(AdmissionInquiry)
class AdmissionInquiryAdmin(ModelAdmin):
    list_display = ("student_name", "phone", "email", "interested_program", "status", "created_at")
    list_filter = ("status", "interested_program", "created_at")
    list_editable = ("status",)
    search_fields = ("student_name", "phone", "email", "previous_education")
    readonly_fields = ("created_at",)
    actions = ["export_as_csv"]

    @admin.action(description="Export selected inquiries to CSV")
    def export_as_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="admission_inquiries.csv"'
        writer = csv.writer(response)
        writer.writerow(["Student Name", "Phone", "Email", "Interested Program", "Previous Education", "Status", "Created At", "Message"])
        for obj in queryset:
            writer.writerow([
                obj.student_name,
                obj.phone,
                obj.email,
                obj.interested_program.title if obj.interested_program else "",
                obj.previous_education,
                obj.get_status_display(),
                obj.created_at.strftime("%Y-%m-%d %H:%M"),
                obj.message,
            ])
        return response
