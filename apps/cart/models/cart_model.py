from uuid import uuid4

from django.conf import settings
from django.db import models


class CartModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    customer = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart")
