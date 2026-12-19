"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from catalog.coffee_guide import COFFEES
from catalog.coffee_profiles import PROFILES
from catalog.views.origins import coffee_origins
from catalog.views import StorefrontHomeView
from catalog.views.coffee_view import CoffeeDetailView, CoffeeQuizView

from core.branding import SITE_NAME_EN

admin.site.site_header = SITE_NAME_EN
admin.site.site_title = SITE_NAME_EN

urlpatterns = [
    path("coffee-origins/", coffee_origins, name="coffee-origins"),
    path('', StorefrontHomeView, name='home'),
    path(
        'coffees/',
        TemplateView.as_view(
            template_name="coffee_guide.html",
            extra_context={"drinks": [(coffee, PROFILES[coffee.slug]) for coffee in COFFEES]},
        ),
        name='coffee-guide',
    ),
    path('coffees/quiz/', CoffeeQuizView, name='coffee-quiz'),
    path('coffees/<slug:slug>/', CoffeeDetailView, name='coffee-detail'),
    path('admin/', admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("products/", include("catalog.urls")),
    path("cart/", include("cart.urls")),
    path("orders/", include("orders.urls")),
    path("back-office/", include("back_office.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
