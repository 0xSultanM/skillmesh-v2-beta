from django.urls import path

from . import views

urlpatterns = [
    path("create/", views.create_or_update, name="passport-create"),
    path("lookup/", views.lookup, name="passport-lookup"),
    path("discoverable/", views.set_discoverable, name="passport-discoverable"),
    path("<str:public_id>/", views.detail, name="passport-detail"),
    path("<str:public_id>/revoke/", views.revoke, name="passport-revoke"),
]
