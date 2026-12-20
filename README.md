<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/crogent-logo-on-dark.svg">
    <img src=".github/assets/crogent-logo.svg" width="192" alt="Crogent">
  </picture>
</p>

<h1 align="center">Crogent Examples</h1>

<p align="center">See what happens when an agent confirms an order that never reached the database.</p>

<p align="center">
  <a href="https://github.com/Dhanushgunji/crogent-examples/actions/workflows/examples.yml"><img alt="Examples" src="https://github.com/Dhanushgunji/crogent-examples/actions/workflows/examples.yml/badge.svg"></a>
  <a href="https://pypi.org/project/crogent/"><img alt="Crogent on PyPI" src="https://img.shields.io/pypi/v/crogent.svg"></a>
  <a href="https://github.com/marketplace/actions/crogent-verification"><img alt="Crogent Verification on GitHub Marketplace" src="https://img.shields.io/github/v/release/Dhanushgunji/crogent.svg?label=GitHub%20Marketplace&amp;logo=github&amp;color=24292f"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-22863a"></a>
</p>

<p align="center">
  <a href="https://github.com/Dhanushgunji/crogent">Crogent</a> ·
  <a href="https://crogent.codela.in/demo">Live demo</a> ·
  <a href="#try-it-locally">Quickstart</a> ·
  <a href="#agent-frameworks">Agent frameworks</a> ·
  <a href="https://github.com/Dhanushgunji/crogent-python">Python SDK</a> ·
  <a href="https://github.com/Dhanushgunji/crogent-python/blob/main/docs/guide.md">API guide</a> ·
  <a href="#contribute">Contribute</a> ·
  <a href="https://github.com/Dhanushgunji/crogent-examples/issues">Suggest an example</a>
</p>

## One claim, three outcomes

The agent tells a customer “Order ORD-4121 is confirmed.” Keep the message the same and change the evidence behind it.

```text
Agent    "Order ORD-4121 is confirmed."
FAILED   No matching order
FAILED   Expected confirmed, found pending
PASSED   Confirmed order found
```

[Run the example](examples/orders.py) to see why checking the order number alone can miss a problem. The first row belongs to another customer order. The next one has the right number but still needs confirmation.

## Try it locally

For a quick offline check, install the [Crogent CLI](https://pypi.org/project/crogent/) in a virtual environment.

```sh
pip install crogent
crogent demo
```

To edit the example scripts, use Python 3.11+ and Git in the same environment.

```sh
git clone https://github.com/Dhanushgunji/crogent-examples.git
cd crogent-examples
python examples/orders.py
```

After installation the examples work offline. They build real check definitions with the Crogent SDK. Small local comparisons illustrate the outcomes using SQLite and fictional provider records. No account, backend or payment credentials are required.

| Example | What to change | Run |
| --- | --- | --- |
| [Missing order](examples/orders.py) | Confirm the wrong reference or leave the order pending | `python examples/orders.py` |
| [Stripe](examples/payments.py) | Compare a $100 claim with a $90 payment | `python examples/payments.py stripe` |
| [Razorpay](examples/payments.py) | Link a refund to the wrong payment or leave it pending | `python examples/payments.py razorpay` |

Add `--show-checks` to either payment command to inspect the SDK payloads. Each example uses integer cents. A pending result leaves the outcome open. The local example labels unfamiliar states `UNKNOWN`.

## GitHub Actions

The [order verification workflow](.github/workflows/verify-order.yml) runs on pushes and pull requests. It creates a sample record and uses [`Dhanushgunji/crogent@v1.0.1`](https://github.com/marketplace/actions/crogent-verification) to verify the reference and status before the next step.

To try it in your own repository, copy the workflow to `.github/workflows/verify-order.yml` on the default branch. Under **Actions → Verify an order → Run workflow**, select a scenario.

| Scenario | Decision | Next step |
| --- | --- | --- |
| `confirmed` | `passed` (0) | Runs |
| `pending` | `failed` (1) | Skipped |
| `missing-source` | `error` (2) | Skipped |

The last two runs intentionally turn red. The final reporting step still shows the decision. Replace the sample producer with your test output before relying on the check. [JSON, file and SQLite examples](https://crogent.codela.in/docs/github-action)

## Agent frameworks

Each example uses the real framework and the Crogent CLI with fictional evidence. No model key, payment account or hosted workspace is required. A failed check holds the draft. A passing check releases it locally. No messages or transactions are sent.

From the cloned repository, use a **fresh Python 3.12 virtual environment for each example**. These CrewAI and OpenAI Agents SDK versions require different major versions of the OpenAI client. Each requirements file installs Crogent too.

### LangGraph · route an order confirmation

The [conditional edge](frameworks/langgraph_orders.py) checks a temporary SQLite database. An unrelated order and a pending order both take the hold branch. The confirmed order takes the send branch.

```sh
python -m pip install -r frameworks/requirements/langgraph.txt
python -m frameworks.langgraph_orders
```

### CrewAI · check a payment receipt

A [Flow listener](frameworks/crewai_payments.py) checks the payment ID, status, amount and currency together. A decline, a $90 capture and the wrong payment ID all hold the $100 receipt. Only the correct capture passes.

```sh
python -m pip install -r frameworks/requirements/crewai.txt
python -m frameworks.crewai_payments
```

### OpenAI Agents SDK · guard a refund reply

The [Runner and output guardrail](frameworks/openai_refunds.py) use a local model that always drafts the same refund confirmation. Pending, failed and mislinked refunds trigger the guardrail. A processed refund for the right payment passes.

```sh
python -m pip install -r frameworks/requirements/openai-agents.txt
python -m frameworks.openai_refunds
```

Each script exits successfully only when its decisions match the expected outcomes. A CLI or data source error stops the run. [Read the walkthrough](https://crogent.codela.in/docs/frameworks) or inspect [how Crogent reads the evidence](frameworks/evidence.py).

## Read the payment results

The two payment scripts use the same seven cases. A correct payment and a refund linked to that payment pass. A declined payment, a $90 payment against a $100 claim, a failed refund and a refund for a different payment fail. An unfinished refund stays pending.

To try your own counterexample, change the fictional amount in [payments.py](examples/payments.py) and rerun the script with `--show-checks`. Compare the simulated record with the amount in the SDK payload.

## Connect your agent

Use the [SDK quickstart](https://github.com/Dhanushgunji/crogent-python#connect-your-agent) with a configured test workspace. Replace the sample IDs with your own test references. Keep provider credentials on the server. The local comparisons cover only these examples and cannot authorize a payment, retry or refund.

## Contribute

[Suggest a scenario](https://github.com/Dhanushgunji/crogent-examples/issues/new) or send a pull request with a runnable script, a passing case and a counterexample. Use fictional data only and run `python -m unittest discover -s tests` before submitting. See [security reporting](SECURITY.md) and the [MIT license](LICENSE).

Built by CodeLA. ❤️
