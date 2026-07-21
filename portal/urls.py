from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "portal"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="portal:home"), name="logout"),
    path("register/", views.register, name="register"),
    path("news/", views.news_list, name="news_list"),
    path("news/<slug:slug>/", views.news_detail, name="news_detail"),
    path("links/", views.links, name="links"),
    path("documents/", views.documents, name="documents"),
    path("directory/", views.directory, name="directory"),
    path("gallery/", views.gallery, name="gallery"),
    path("runtime/", views.runtime_dashboard, name="runtime_dashboard"),
    path("runtime/export/", views.runtime_export, name="runtime_export"),
    path("runtime/create/", views.runtime_create, name="runtime_create"),
    path("runtime/edit/", views.runtime_edit, name="runtime_edit"),
]
