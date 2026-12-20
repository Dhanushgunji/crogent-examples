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
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-22863a"></a>
</p>

<p align="center">
  <a href="https://github.com/Dhanushgunji/crogent">Crogent</a> ·
  <a href="https://crogent.codela.in/demo">Live demo</a> ·
  <a href="#try-it-locally">Quickstart</a> ·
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

## Read the payment results

The two payment scripts use the same seven cases. A correct payment and a refund linked to that payment pass. A declined payment, a $90 payment against a $100 claim, a failed refund and a refund for a different payment fail. An unfinished refund stays pending.

To try your own counterexample, change the fictional amount in [payments.py](examples/payments.py) and rerun the script with `--show-checks`. Compare the simulated record with the amount in the SDK payload.

## Connect your agent

Use the [SDK quickstart](https://github.com/Dhanushgunji/crogent-python#connect-your-agent) with a configured test workspace. Replace the sample IDs with your own test references. Keep provider credentials on the server. The local comparisons cover only these examples and cannot authorize a payment, retry or refund.

## Contribute

[Suggest a scenario](https://github.com/Dhanushgunji/crogent-examples/issues/new) or send a pull request with a runnable script, a passing case and a counterexample. Use fictional data only and run `python -m unittest discover -s tests` before submitting. See [security reporting](SECURITY.md) and the [MIT license](LICENSE).

Built by CodeLA. ❤️
