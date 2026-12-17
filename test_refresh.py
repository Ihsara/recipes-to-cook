import json
import tempfile
import unittest
from pathlib import Path

from refresh import build, initialize


class TrackerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "demo"
        initialize(self.root, demo=True)
        self.ledger = self.root / "orders/history.json"
        self.order = json.loads(self.ledger.read_text(encoding="utf-8"))[0]

    def save(self, *orders):
        self.ledger.write_text(json.dumps(orders), encoding="utf-8")

    def test_shared_purchase(self):
        report = build(self.root)
        self.assertIn("1 confirmed order", report)
        self.assertIn("€1.10 net product spend", report)
        self.assertEqual(report.count("json) · **1 order**"), 2)
        self.assertIn("€2.40/kg", report)

    def test_duplicate_reference(self):
        self.save(self.order, self.order)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            build(self.root)

    def test_refund_and_cancellation(self):
        self.order["lines"][0]["refund_cents"] = 20
        self.save(self.order, dict(self.order, ref="other", status="cancelled"))
        self.assertIn("€0.90 net product spend", build(self.root))

    def test_unknown_video(self):
        self.order["lines"][0]["recipes"] = ["missing"]
        self.save(self.order)
        with self.assertRaises(ValueError):
            build(self.root)

    def test_empty_ledger_and_cart(self):
        self.save()
        cart = dict(store="Demo", date="2025-01-02", state="basket", estimated_cents=110)
        (self.root / "baskets/cart.json").write_text(json.dumps(cart), encoding="utf-8")
        self.assertIn("0 confirmed orders", build(self.root))
        self.assertIn("€0.00 net product spend", build(self.root))

    def test_invalid_source(self):
        path = self.root / "recipes/YouTube/porridge.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        record["url"] = "file:///example"
        path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(ValueError):
            build(self.root)


if __name__ == "__main__":
    unittest.main()
