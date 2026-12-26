from django.urls import path
from . import views

urlpatterns = [
    path("vapid-public-key/", views.vapid_public_key, name="push_vapid_key"),
    path("subscribe/", views.subscribe, name="push_subscribe"),
    path("unsubscribe/", views.unsubscribe, name="push_unsubscribe"),
]
