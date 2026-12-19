from django.db import models


class OriginModel(models.Model):
    code = models.CharField(max_length=2, unique=True, choices=[
        ("ET", "Ethiopia"), ("BR", "Brazil"), ("CO", "Colombia"), ("KE", "Kenya"),
    ])
    name = models.CharField(max_length=80)
    english_name = models.CharField(max_length=80)
    notes = models.CharField(max_length=250)
    elevation_min = models.PositiveIntegerField()
    elevation_max = models.PositiveIntegerField()
    processing = models.CharField(max_length=200)
    photo = models.ImageField(upload_to="origins/", blank=True)
    is_published = models.BooleanField(default=False)
    products = models.ManyToManyField("ProductModel", related_name="origins", blank=True)

    class Meta:
        verbose_name = "coffee origin"
        ordering = ("id",)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(elevation_min__lte=models.F("elevation_max")),
                name="origin_elevation_order",
                violation_error_message="Minimum elevation cannot exceed maximum elevation.",
            ),
        ]

    def __str__(self):
        return self.name
