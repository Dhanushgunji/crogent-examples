import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from frameworks.evidence import check_record, verify


class EvidenceTests(unittest.TestCase):
    def test_normalized_record(self):
        expected = {"id": "r1", "amount": 10000, "currency": "USD", "status": "processed"}
        self.assertTrue(check_record("refund", expected, expected.copy()))
        for change in [{"id": "r2"}, {"amount": "10000"}, {"currency": "EUR"},
                       {"status": "pending"}, {"extra": True}]:
            with self.subTest(change=change):
                self.assertFalse(check_record("refund", expected, {**expected, **change}))

    def test_source_error_stops_workflow(self):
        with TemporaryDirectory() as folder:
            with self.assertRaises(RuntimeError):
                verify("sqlite", str(Path(folder) / "missing.db"),
                       "--table", "orders", "--where", "ref=A")
