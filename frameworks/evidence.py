"""Use the installed Crogent CLI. Never turn a source error into a verdict."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def verify(*args: str) -> bool:
    result = subprocess.run(
        [sys.executable, "-m", "crogent", *args, "--json"],
        capture_output=True, text=True, timeout=15,
    )
    if result.returncode not in (0, 1):
        raise RuntimeError(f"Crogent could not verify evidence: {result.stderr or result.stdout}")
    verdict, = json.loads(result.stdout)
    if verdict["status"] != ("passed" if result.returncode == 0 else "failed"):
        raise RuntimeError("Unexpected CLI verdict")
    return result.returncode == 0


def check_record(field: str, expected: dict, actual: dict) -> bool:
    # Compare a whole normalized record so a matching status alone cannot pass.
    with TemporaryDirectory() as folder:
        path = Path(folder) / "provider.json"
        path.write_text(json.dumps({field: actual}), encoding="utf8")
        return verify("json", str(path), "--field", field,
                      "--equals", json.dumps(expected), "--typed")


def report(scenario: str, allowed: bool, expected: bool) -> None:
    if allowed != expected:
        raise AssertionError(f"Unexpected decision for {scenario}")
    print(f"{'PASSED' if allowed else 'FAILED'}  {scenario}  ->  {'send' if allowed else 'hold'}")
