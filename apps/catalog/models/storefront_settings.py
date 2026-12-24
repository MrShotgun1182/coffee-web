from django.db import models


class StorefrontSettings(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    rain_enabled = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(id=1), name="single_storefront_settings"),
        ]

    @classmethod
    def rain_is_enabled(cls):
        return cls.objects.filter(pk=1, rain_enabled=True).exists()
