from django.conf import settings
from django.db import models


class CafePhotoModel(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cafe_photo")
    # Store only a small, re-encoded preview, outside the public media directory.
    webp = models.BinaryField()
