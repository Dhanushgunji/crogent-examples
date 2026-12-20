"""Exercise the SDK with fictional provider responses. No transactions are made."""
import argparse
import json

import crogent


def checks(provider):
    usd = dict(amount=10_000, currency="USD")
    if provider == "stripe":
        return (
            crogent.stripe_payment("pi_example", **usd),
            crogent.stripe_refund("re_example", payment="pi_example", **usd),
        )
    if provider == "razorpay":
        return (
            crogent.razorpay_payment("pay_example", **usd),
            crogent.razorpay_refund("rfnd_example", payment_id="pay_example", **usd),
        )
    raise ValueError(provider)


def compare(check, record):
    """Compare simplified fixtures only. Provider APIs have additional fields and states."""
    is_refund = "refund_id" in check
    expected = check.get("refund_id") if is_refund else check["payment_id"]
    if record.get("id") != expected:
        return "FAILED"
    if is_refund and record.get("original") != check.get("payment", check.get("payment_id")):
        return "FAILED"
    if record.get("status") == "failed":
        return "FAILED"
    if record.get("status") in ("pending", "processing"):
        return "PENDING"
    success = {"stripe_payment": "succeeded", "stripe_refund": "succeeded",
               "razorpay_payment": "captured", "razorpay_refund": "processed"}
    if record.get("status") != success[check["type"]]:
        return "UNKNOWN"
    if any(record.get(k) != check[k] for k in ("amount", "currency")):
        return "FAILED"
    return "PASSED"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=["stripe", "razorpay"])
    parser.add_argument("--show-checks", action="store_true")
    provider = (args := parser.parse_args()).provider
    payment, refund = checks(provider)
    if args.show_checks:
        print(json.dumps([payment, refund], indent=2))
    stripe = provider == "stripe"
    paid = dict(id="pi_example" if stripe else "pay_example", amount=10000,
                currency="USD", status="succeeded" if stripe else "captured")
    returned = dict(id="re_example" if stripe else "rfnd_example", original=paid["id"],
                    amount=10000, currency="USD", status="succeeded" if stripe else "processed")
    for label, check, record in [
        ("$100 payment", payment, paid),
        ("$100 payment declined", payment, dict(paid, status="failed")),
        ("Only $90 paid", payment, dict(paid, amount=9000)),
        ("$100 refund", refund, returned),
        ("Refund pending", refund, dict(returned, status="pending")),
        ("Refund failed", refund, dict(returned, status="failed")),
        ("Wrong original payment", refund, dict(returned, original="other")),
    ]:
        print(f"{compare(check, record):8} {label}")


if __name__ == "__main__":
    main()
