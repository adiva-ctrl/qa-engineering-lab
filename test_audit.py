"""Independent reconciliation checks for fictional end-of-shift records."""
from collections import Counter
from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class Shift:
    approved: tuple = (("A17", "R3"), ("B20", "R3"))
    receipts: tuple = (("A17", "K1", "R3"),)
    movements: tuple = (("A17", "atomizer", -1), ("A17", "cap", -1))
    opening: tuple = (("atomizer", 2), ("cap", 1))
    closing: tuple = (("atomizer", 1), ("cap", 0))


def audit(shift):
    errors = set()
    approved = dict(shift.approved)
    orders, keys = set(), set()
    expected = Counter()
    for order, key, revision in shift.receipts:
        if order in orders or key in keys:
            errors.add("duplicate")
        if approved.get(order) != revision:
            errors.add("revision")
        orders.add(order)
        keys.add(key)
        for sku in ("atomizer", "cap"):
            expected[order, sku, -1] += 1
    if expected != Counter(shift.movements):
        errors.add("coverage")
    balance = dict(shift.opening)
    for _, sku, delta in shift.movements:
        balance[sku] = balance.get(sku, 0) + delta
    if balance != dict(shift.closing) or min(balance.values(), default=0) < 0:
        errors.add("balance")
    return errors


class Reconciliation(unittest.TestCase):
    def test_control(self):
        self.assertEqual(audit(Shift()), set())

    def test_seeded_defects(self):
        good = Shift()
        cases = [
            ("wrong version", {"receipts": (("A17", "K1", "R4"),)}, {"revision"}),
            ("double submit", {"receipts": good.receipts * 2}, {"duplicate", "coverage"}),
            ("lost cap debit", {"movements": good.movements[:1]}, {"coverage", "balance"}),
            ("wrong order, totals match", {"movements": (("B20", "atomizer", -1),
                                                        ("A17", "cap", -1))}, {"coverage"}),
            ("manual stock edit", {"closing": good.opening}, {"balance"}),
            ("key collision", {"receipts": good.receipts + (("B20", "K1", "R3"),)},
             {"duplicate", "coverage"}),
        ]
        for name, changes, expected in cases:
            with self.subTest(name=name):
                self.assertEqual(audit(replace(good, **changes)), expected)
