from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import (
    SiteSettings,
    PageContent,
    Facility,
    PracticalTraining,
    Testimonial,
    ContactMessage,
    ActivityLog,
)


@admin.register(SiteSettings)
class SiteSettingsAdmin(ModelAdmin):
    list_display = ("site_name", "phone", "email", "updated_at")
    fieldsets = (
        ("Brand & Hero", {"fields": ("site_name", "short_name", "tagline", "hero_description", "logo", "hero_image", "mobile_hero_image")}),
        ("Contact Information", {"fields": ("address", "phone", "whatsapp_number", "email", "opening_hours")}),
        ("Social Media & Map", {"fields": ("facebook_url", "instagram_url", "youtube_url", "tiktok_url", "google_map_embed")}),
        ("Default SEO", {"fields": ("meta_title", "meta_description")}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()


@admin.register(PageContent)
class PageContentAdmin(ModelAdmin):
    list_display = ("title", "slug", "is_published", "updated_at")
    list_filter = ("is_published", "slug")
    search_fields = ("title", "content")


@admin.register(Facility)
class FacilityAdmin(ModelAdmin):
    list_display = ("name", "category", "is_verified", "is_active", "order")
    list_filter = ("category", "is_verified", "is_active")
    list_editable = ("is_verified", "is_active", "order")
    search_fields = ("name", "short_description")


@admin.register(PracticalTraining)
class PracticalTrainingAdmin(ModelAdmin):
    list_display = ("title", "area", "is_verified", "is_active", "order")
    list_filter = ("area", "is_verified", "is_active")
    list_editable = ("is_verified", "is_active", "order")
    search_fields = ("title", "area", "description")


@admin.register(Testimonial)
class TestimonialAdmin(ModelAdmin):
    list_display = ("author_name", "role_or_batch", "is_verified", "is_published", "order")
    list_filter = ("is_verified", "is_published")
    list_editable = ("is_verified", "is_published", "order")
    search_fields = ("author_name", "quote")


@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ("name", "email", "subject", "status", "created_at")
    list_filter = ("status", "created_at")
    list_editable = ("status",)
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("created_at",)


@admin.register(ActivityLog)
class ActivityLogAdmin(ModelAdmin):
    list_display = ("action", "target", "user", "created_at")
    list_filter = ("created_at",)
    search_fields = ("action", "target", "details")
    readonly_fields = ("user", "action", "target", "details", "created_at")

    def has_add_permission(self, request):
        return False
