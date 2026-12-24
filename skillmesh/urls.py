from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.static import serve as static_serve

from analyzer import github_auth
from passport import views as passport_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("analyzer.urls")),
    path("api/passport/", include("passport.urls")),
    path("api/screening/", passport_views.screening_api, name="screening-api"),
    path("screening/", passport_views.screening_page, name="screening"),
    path("p/<str:public_id>/", passport_views.public_passport, name="passport-public"),
    path("p/<str:public_id>/og.png", passport_views.passport_og, name="passport-og"),
    path("auth/github/login/", github_auth.login, name="github-login"),
    path("auth/github/callback/", github_auth.callback, name="github-callback"),
    path("auth/github/logout/", github_auth.logout, name="github-logout"),
    path("docs/", include("docs.urls")),
    path("recruiter/", include("recruiter.urls")),
    path("", include("web.urls")),
]

# Serve media files through Django (needed on Vercel since filesystem is ephemeral)
urlpatterns += [
    path("media/<path:path>", static_serve, {"document_root": settings.MEDIA_ROOT}),
]
