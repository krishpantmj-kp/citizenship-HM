from django.conf import settings
from .models import SiteSettings


def site_context(request):
    site = SiteSettings.get_solo()
    return {
        "site_settings": site,
        "vapid_public_key": getattr(settings, "VAPID_PUBLIC_KEY", ""),
    }
