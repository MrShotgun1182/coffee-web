from django.urls import path

from accounts import views as accounts_views

app_name = "accounts"

urlpatterns = [
    path("register/", accounts_views.RegisterView, name="register"),
    path("login/", accounts_views.LoginView, name="login"),
    path("logout/", accounts_views.LogoutView, name="logout"),
    path("profile/", accounts_views.ProfileView, name="profile"),
]
