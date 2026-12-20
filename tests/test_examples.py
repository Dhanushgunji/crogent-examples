import sqlite3
import unittest
from contextlib import closing

from examples import orders, payments


class Examples(unittest.TestCase):
    def test_order(self):
        check = orders.order_check("ORD-4121")
        self.assertEqual(check["type"], "db_row")
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE orders (ref TEXT, status TEXT)")
            db.execute("INSERT INTO orders VALUES ('ORD-4120', 'confirmed')")
            self.assertIn("No matching", orders.compare(db, check))
            db.execute("INSERT INTO orders VALUES ('ORD-4121', 'pending')")
            self.assertIn("found pending", orders.compare(db, check))
            db.execute("UPDATE orders SET status = 'confirmed'")
            self.assertIn("PASSED", orders.compare(db, check))

    def test_providers(self):
        for provider, pid, rid, paid, returned in [
            ("stripe", "pi_example", "re_example", "succeeded", "succeeded"),
            ("razorpay", "pay_example", "rfnd_example", "captured", "processed"),
        ]:
            with self.subTest(provider=provider):
                payment, refund = payments.checks(provider)
                for check, record in [
                    (payment, dict(id=pid, status=paid, amount=10000, currency="USD")),
                    (refund, dict(id=rid, original=pid, status=returned, amount=10000, currency="USD")),
                ]:
                    self.assertEqual(payments.compare(check, record), "PASSED")
                    for change in [dict(id="other"), dict(currency="EUR"),
                                   dict(amount=9000), dict(status="failed")]:
                        self.assertEqual(payments.compare(check, dict(record, **change)), "FAILED")
                    self.assertEqual(payments.compare(check, dict(record, status="pending")), "PENDING")
                    self.assertEqual(payments.compare(check, dict(record, status="new")), "UNKNOWN")
                self.assertEqual(payments.compare(refund, dict(record, original="other")), "FAILED")
