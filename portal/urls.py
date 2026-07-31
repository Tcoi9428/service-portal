from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "portal"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("about/service/", views.about_service, name="about_service"),
    path("about/engineering/", views.engineering, name="engineering"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="portal:home"), name="logout"),
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("profile/engineering-documents/", views.engineering_documents, name="engineering_documents"),
    path("profile/engineering-documents/import/", views.engineering_documents_import, name="engineering_documents_import"),
    path("profile/engineering-coefficients/", views.engineering_coefficients, name="engineering_coefficients"),
    path("news/", views.news_list, name="news_list"),
    path("news/<slug:slug>/", views.news_detail, name="news_detail"),
    path("links/", views.links, name="links"),
    path("documents/", views.documents, name="documents"),
    path("directory/", views.directory, name="directory"),
    path("directory/employees/", views.employee_directory, name="employee_directory"),
    path("directory/contractors/", views.contractor_directory, name="contractor_directory"),
    path("gallery/", views.gallery, name="gallery"),
    path("runtime/", views.runtime_dashboard, name="runtime_dashboard"),
    path("runtime/export/", views.runtime_export, name="runtime_export"),
    path("runtime/create/", views.runtime_create, name="runtime_create"),
    path("runtime/edit/", views.runtime_edit, name="runtime_edit"),
]
