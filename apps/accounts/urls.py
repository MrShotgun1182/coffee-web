from django.urls import path

from accounts import views as accounts_views
from accounts.views.cafe_photo import CafePhotoView
from accounts.views.dashboard import reorder

app_name = "accounts"

urlpatterns = [
    path("orders/<uuid:order_id>/reorder/", reorder, name="reorder"),
    path("cafe-photo/<uuid:user_id>/", CafePhotoView, name="cafe_photo"),
    path("register/", accounts_views.RegisterView, name="register"),
    path("login/", accounts_views.LoginView, name="login"),
    path("logout/", accounts_views.LogoutView, name="logout"),
    path("profile/", accounts_views.ProfileView, name="profile"),
]
