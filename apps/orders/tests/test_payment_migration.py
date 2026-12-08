from datetime import date, time
from uuid import uuid4

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class ReceiptPaymentMigrationTests(TransactionTestCase):
    def test_existing_unpaid_order_keeps_its_snapshots(self):
        executor = MigrationExecutor(connection)
        previous = [("orders", "0001_initial")]
        latest = executor.loader.graph.leaf_nodes()
        try:
            executor.migrate(previous)
            old_models = executor.loader.project_state(previous).apps
            customer = old_models.get_model("accounts", "UserModel").objects.create(mobile="+989123400000")
            original = old_models.get_model("orders", "OrderModel").objects.create(
                customer_id=customer.pk, checkout_attempt=uuid4(), delivery_address="Tehran",
                delivery_date=date(2026, 12, 7), delivery_window_label="Early",
                delivery_window_start=time(8), delivery_window_end=time(10), total_toman=1234,
            )
        finally:
            executor = MigrationExecutor(connection)
            executor.migrate(latest)
        models = executor.loader.project_state(latest).apps
        restored = models.get_model("orders", "OrderModel").objects.get(pk=original.pk)
        self.assertEqual(restored.status, "awaiting_payment")
        self.assertEqual(restored.payment_status, "pending")
        self.assertEqual(restored.delivery_window_start, time(8))
        self.assertEqual(restored.total_toman, 1234)
        self.assertEqual(restored.bank_destination, {})
