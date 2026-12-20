"""Gate a payment receipt with a CrewAI Flow listener."""
import os

os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
os.environ["OTEL_SDK_DISABLED"] = "true"
os.environ["CREWAI_TRACING_ENABLED"] = "false"

from crewai.flow.flow import Flow, listen, start

from .evidence import check_record, report

EXPECTED = {"id": "pay_4121", "amount": 10000, "currency": "USD", "status": "captured"}


class ReceiptFlow(Flow):
    @start()
    def draft_receipt(self):
        return "Payment pay_4121 received for $100.00 USD."

    @listen(draft_receipt)
    def release_receipt(self, draft):
        if check_record("payment", EXPECTED, self.state["payment"]):
            return draft
        return "Payment needs review."


def main():
    for label, changes, expected in [
        ("declined", {"status": "failed"}, False),
        ("underpaid", {"amount": 9000}, False),
        ("wrong payment", {"id": "pay_9999"}, False),
        ("captured", {}, True),
    ]:
        payment = {**EXPECTED, **changes}
        reply = ReceiptFlow().kickoff(inputs={"payment": payment})
        if reply not in ("Payment needs review.", "Payment pay_4121 received for $100.00 USD."):
            raise RuntimeError("Missing receipt decision")
        report(label, reply != "Payment needs review.", expected)


if __name__ == "__main__":
    main()
