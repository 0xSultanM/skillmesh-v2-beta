from django.urls import path

from . import views

urlpatterns = [
    path("create/", views.create_or_update, name="passport-create"),
    path("lookup/", views.lookup, name="passport-lookup"),
    path("discoverable/", views.set_discoverable, name="passport-discoverable"),
    path("requests/", views.list_contact_requests, name="passport-requests"),
    path("requests/respond/", views.respond_contact_request, name="passport-request-respond"),
    path("<str:public_id>/", views.detail, name="passport-detail"),
    path("<str:public_id>/revoke/", views.revoke, name="passport-revoke"),
]
