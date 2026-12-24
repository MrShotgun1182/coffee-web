from django.db import models


class PurchaseFeedbackModel(models.Model):
    order = models.OneToOneField("orders.OrderModel", on_delete=models.CASCADE, related_name="purchase_feedback")
    text = models.CharField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def customer(self):
        return self.order.customer

    class Meta:
        ordering = ["-created_at", "-pk"]
