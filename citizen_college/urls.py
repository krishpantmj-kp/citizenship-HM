from django.contrib import admin
from django.contrib.sitemaps import Sitemap
from django.contrib.sitemaps.views import sitemap
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include, reverse

from core import views as core_views
from academics.models import Program
from notices.models import Notice


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return [
            "home", "about", "academics", "practical_training", "facilities",
            "admissions", "career", "student_life", "gallery", "notice_list",
            "events", "faculty", "contact", "privacy", "terms",
        ]

    def location(self, item):
        return reverse(item)


class ProgramSitemap(Sitemap):
    priority = 0.9
    changefreq = "monthly"

    def items(self):
        return Program.objects.exclude(status="archived")


class NoticeSitemap(Sitemap):
    priority = 0.7
    changefreq = "daily"

    def items(self):
        return Notice.objects.filter(status="published")


sitemaps = {
    "static": StaticViewSitemap,
    "programs": ProgramSitemap,
    "notices": NoticeSitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    path("push/", include("notifications.urls")),
    path("", core_views.home, name="home"),
    path("about/", core_views.about, name="about"),
    path("academics/", core_views.academics_view, name="academics"),
    path("academics/<slug:slug>/", core_views.program_detail, name="program_detail"),
    path("practical-training/", core_views.practical_training, name="practical_training"),
    path("facilities/", core_views.facilities_view, name="facilities"),
    path("admissions/", core_views.admissions_view, name="admissions"),
    path("career-internship/", core_views.career_view, name="career"),
    path("student-life/", core_views.student_life, name="student_life"),
    path("gallery/", core_views.gallery_view, name="gallery"),
    path("notices/", core_views.notice_list, name="notice_list"),
    path("notices/<slug:slug>/", core_views.notice_detail, name="notice_detail"),
    path("events/", core_views.events_view, name="events"),
    path("faculty/", core_views.faculty_view, name="faculty"),
    path("contact/", core_views.contact_view, name="contact"),
    path("privacy-policy/", core_views.static_page, {"slug": "privacy", "default_title": "Privacy Policy"}, name="privacy"),
    path("terms-and-conditions/", core_views.static_page, {"slug": "terms", "default_title": "Terms & Conditions"}, name="terms"),
    path("offline/", core_views.offline_view, name="offline"),
    path("robots.txt", core_views.robots_txt, name="robots_txt"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    path("sw.js", core_views.service_worker, name="service_worker"),
    path("manifest.webmanifest", core_views.manifest_webmanifest, name="manifest_webmanifest"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
