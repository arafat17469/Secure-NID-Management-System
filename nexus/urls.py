from django.views.generic import TemplateView
from .workflow import reviews
from django.urls import path
from portal.urls import urlpatterns as desktop
from . import api, auth

urlpatterns = [
    path("", api.dashboard, name="home"),
    path("reviews/", reviews),
    path("signout/", TemplateView.as_view(template_name="logout_confirm.html")),
    path("otp/", auth.challenge),
    path("api/overview/", api.overview),
    path("report/<str:kind>/", api.report),
    path("card/<uuid:ref>/", api.card),
    path("verify/<str:signature>/", api.verify),
] + desktop[1:]
