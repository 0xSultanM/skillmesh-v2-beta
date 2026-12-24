from django.urls import path

from . import views

urlpatterns = [
    # marketing site
    path("", views.home, name="home"),
    path("product/", views.product, name="product"),
    path("pricing/", views.pricing, name="pricing"),
    path("verification/", views.verification, name="verification"),
    path("about/", views.about, name="about"),
    path("terms/", views.terms, name="terms"),

    # application
    path("app/", views.index, name="index"),
    path("quiz/<slug:slug>/", views.quiz, name="quiz"),
    path("passport/", views.passport_page, name="passport"),
    path("roadmap/", views.roadmap, name="roadmap"),
    path("result/", views.result, name="result"),
    path("tutmesh/", views.tutmesh, name="tutmesh"),
    path("history/", views.history, name="history"),
    path("method/", views.method, name="method"),
    path("privacy/", views.privacy, name="privacy"),
]
