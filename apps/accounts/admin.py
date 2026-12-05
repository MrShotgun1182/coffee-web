from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm
from django.http import HttpRequest

from accounts import models as accounts_models


class AccountChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = accounts_models.UserModel
        fields = ("full_name", "is_active")


@admin.register(accounts_models.UserModel)
class AccountAdmin(UserAdmin):
    form = AccountChangeForm
    ordering = ("mobile",)
    list_display = ("mobile", "full_name", "is_active", "is_staff")
    search_fields = ("mobile", "full_name")
    readonly_fields = ("mobile", "is_staff", "is_superuser", "last_login", "created_at")
    fieldsets = (
        (None, {"fields": ("mobile", "password", "full_name")}),
        ("Access", {"fields": ("is_active", "is_staff", "is_superuser")}),
        ("Dates", {"fields": ("last_login", "created_at")}),
    )
    filter_horizontal = ()

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False
