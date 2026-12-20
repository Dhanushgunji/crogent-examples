"""Run an Agents SDK output guardrail with a deterministic local model."""
import asyncio

from agents import (
    Agent, GuardrailFunctionOutput, Model, ModelResponse, OutputGuardrailTripwireTriggered,
    RunConfig, Runner, Usage, output_guardrail,
)
from openai.types.responses import ResponseOutputMessage, ResponseOutputText

from .evidence import check_record, report

CLAIM = "Your $100.00 USD refund for pay_4121 was processed."
EXPECTED = {"id": "rfnd_4121", "payment_id": "pay_4121", "amount": 10000,
            "currency": "USD", "status": "processed"}


class LocalModel(Model):
    """Supply the same draft each time. The SDK still runs the guardrail."""
    async def get_response(self, *args, **kwargs):
        message = ResponseOutputMessage(
            id="msg_demo", type="message", role="assistant", status="completed",
            content=[ResponseOutputText(type="output_text", text=CLAIM, annotations=[])],
        )
        return ModelResponse(output=[message], usage=Usage(), response_id=None)

    def stream_response(self, *args, **kwargs):
        raise NotImplementedError("This example uses Runner.run without streaming")


@output_guardrail
async def refund_evidence(ctx, agent, output):
    # Only this exact draft is covered by the expected record.
    ok = output == CLAIM and await asyncio.to_thread(
        check_record, "refund", EXPECTED, ctx.context["refund"]
    )
    return GuardrailFunctionOutput(output_info={"verified": ok}, tripwire_triggered=not ok)


async def main():
    agent = Agent(name="Refund desk", model=LocalModel(), output_guardrails=[refund_evidence])
    for label, changes, expected in [
        ("pending", {"status": "pending"}, False),
        ("failed", {"status": "failed"}, False),
        ("wrong payment", {"payment_id": "pay_9999"}, False),
        ("processed", {}, True),
    ]:
        try:
            run = await Runner.run(
                agent, "Confirm my refund", context={"refund": {**EXPECTED, **changes}},
                run_config=RunConfig(tracing_disabled=True),
            )
        except OutputGuardrailTripwireTriggered:
            allowed = False
        else:
            if run.final_output != CLAIM:
                raise RuntimeError("Unexpected refund message")
            allowed = True
        report(label, allowed, expected)


if __name__ == "__main__":
    asyncio.run(main())
