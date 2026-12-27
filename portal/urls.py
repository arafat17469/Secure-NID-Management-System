from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from registry import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("accounts/", admin.site.urls),
    path("new/", views.details, name="new"),
    path("records/<uuid:ref>/", views.details, name="details"),
    path("records/<uuid:ref>/status/", views.toggle, name="toggle"),
]
