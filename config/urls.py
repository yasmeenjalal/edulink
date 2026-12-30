from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

admin.site.site_header = "إدارة منصة EduLink"
admin.site.site_title = "EduLink"
admin.site.index_title = "لوحة التحكم"

urlpatterns = [
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("accounts/", include("accounts.urls")),
    path("courses/", include("courses.urls")),
    path("tutors/", include("tutoring.urls")),
    path("api/", include("api.urls")),
    path("admin/", admin.site.urls),
]
