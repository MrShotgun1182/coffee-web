from __future__ import annotations

from uuid import uuid4

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models

from .mobile import normalize_mobile_number


class UserManager(BaseUserManager):
    use_in_migrations = True

    def get_by_natural_key(self, username: str) -> UserModel:
        try:
            mobile = normalize_mobile_number(username)
        except ValidationError as error:
            raise self.model.DoesNotExist from error
        return super().get_by_natural_key(mobile)

    def create_user(
        self, mobile: str, password: str | None = None, *, full_name: str = ""
    ) -> UserModel:
        user = self.model(mobile=normalize_mobile_number(mobile), full_name=full_name)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self, mobile: str, password: str | None = None, *, full_name: str = ""
    ) -> UserModel:
        user = self.model(
            mobile=normalize_mobile_number(mobile),
            full_name=full_name,
            is_staff=True,
            is_superuser=True,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user


class UserModel(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    mobile = models.CharField(
        max_length=13,
        unique=True,
        validators=[RegexValidator(r"\A\+989[0-9]{9}\Z", "Enter a canonical Iranian mobile number.")],
    )
    full_name = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "mobile"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(mobile__regex=r"^\+989[0-9]{9}$"),
                name="accounts_mobile_canonical",
            ),
        ]
