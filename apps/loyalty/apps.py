from django.apps import AppConfig
from django.db import transaction
from django.db.models.signals import post_save


def schedule_replay(sender, instance, raw, **kwargs):
    if raw:
        return
    from .scoring import reconcile

    order_id = getattr(instance, "order_id", instance.pk)
    transaction.on_commit(lambda: reconcile(order_id), robust=True)


class LoyaltyConfig(AppConfig):
    name = "loyalty"

    def ready(self):
        for model in ("OrderModel", "FulfillmentTransitionModel", "ShortageResolutionModel", "ManualReturnModel"):
            post_save.connect(schedule_replay, sender=f"orders.{model}")
