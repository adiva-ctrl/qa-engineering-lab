# The counts match. Did the right order use the bottle?

In this fictional shift, A17 ships and B20 waits. Move the atomizer debit from A17 to B20 and every shelf count still balances. A totals-only test passes. My order-level check catches the error.

## Run the investigation

With Python 3.10+ run `python3 -m unittest -v`. Two tests cover a clean control and six deliberately damaged records. A passing run means each defect triggered exactly the expected alerts. [Inspect the fixtures and assertions](test_audit.py).

| Risk | What I check independently | Release decision |
|---|---|---|
| Wrong approved version | Receipt revision matches the approval record | Block |
| Retry or key collision | One receipt per order and per request key | Block |
| Missing or misattributed stock | Exact movement counts by order, SKU and quantity | Block |
| Unexplained stock change | Opening quantity plus movements equals nonnegative closing stock | Block |

## Reproduce the hardest defect

1. Start with two atomizers and one cap. Pack A17 using revision R3.
2. In a copy of the ledger, assign only the atomizer movement to B20.
3. Reconcile the shelf. One atomizer and zero caps remain, as expected.
4. Reconcile the order. A17 lacks its atomizer debit and B20 has a debit without a receipt. The expected alert is `coverage` alone.

**Triage** — Hold the affected orders. Preserve both records, compare the physical packs to the approved orders and trace the request IDs before making any adjustment. Recheck both orders after correction.

## Where I draw the test boundary

This audit assumes one atomizer and one cap per receipt, no restocks, and trusted opening and approval records. It cannot detect a missing order if every trace of it is absent. In a live rollout I would reconcile against an independent fulfillment queue.

The [transaction tests](https://github.com/adiva-ctrl/inventory-integrity-demo/blob/main/test_packing.py) exercise actual retries, concurrent writers and rollback. This independent audit checks the records left behind.

[Product acceptance criteria](https://github.com/adiva-ctrl/product-management-portfolio) · [Amber Rose McDowell](https://amberrose.online/)
