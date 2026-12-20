"""Reproduce a missing order, then reconcile it against an in-memory database."""
import sqlite3
from contextlib import closing

import crogent


def order_check(ref):
    return crogent.db_row("shop", "orders", {"ref": ref, "status": "confirmed"})


def compare(db, check):
    """This teaching example handles only the two fields in our sample table."""
    fields = check["where"]
    row = db.execute("SELECT status FROM orders WHERE ref = ?", (fields["ref"],)).fetchone()
    if row is None:
        return "FAILED   No matching order"
    if row[0] != fields["status"]:
        return f"FAILED   Expected {fields['status']}, found {row[0]}"
    return "PASSED   Confirmed order found"


def main():
    ref = "ORD-4121"
    check = order_check(ref)
    print(f'Agent    "Order {ref} is confirmed."')
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, status TEXT)")
        db.execute("INSERT INTO orders VALUES ('ORD-4120', 'confirmed')")
        print(compare(db, check))
        db.execute("INSERT INTO orders VALUES (?, 'pending')", (ref,))
        print(compare(db, check))
        db.execute("UPDATE orders SET status = 'confirmed' WHERE ref = ?", (ref,))
        print(compare(db, check))


if __name__ == "__main__":
    main()
