from django.conf import settings
from django.db import models


class CafeProfileModel(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cafe_profile")
    name = models.CharField(max_length=150, blank=True)
    landline = models.CharField(max_length=13, blank=True)
    mobile = models.CharField(max_length=13, blank=True)
    invitation_pending = models.BooleanField(default=False)

    @property
    def is_complete(self):
        return bool(self.user.full_name.strip() and self.name.strip() and (self.landline or self.mobile))
