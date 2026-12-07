from django.urls import path

from .views import DashboardView

app_name = "back_office"

urlpatterns = [
    path("", DashboardView, name="dashboard"),
]
