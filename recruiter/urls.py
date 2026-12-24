from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.login_view, name="recruiter-login"),
    path("logout/", views.logout_view, name="recruiter-logout"),
    path("", views.dashboard, name="recruiter-dashboard"),
    path("candidate/<str:screening_id>/", views.candidate, name="recruiter-candidate"),
    path("candidate/<str:screening_id>/shortlist/", views.toggle_shortlist, name="recruiter-shortlist"),
    path("candidate/<str:screening_id>/request/", views.request_contact, name="recruiter-request"),
    path("requests/", views.requests_view, name="recruiter-requests"),
]
