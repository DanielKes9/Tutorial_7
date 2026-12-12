#!/usr/bin/env python3
"""Break it on purpose: delete a mechanism, and see which test notices.

Each "mutation" below makes one small, deliberate bug in drone.py, in one
mechanism of the spec (SC1, SC2, ...). The script copies the repo to a
temporary folder, puts the bug in the copy, and runs the tests there.
Your own drone.py is never changed.

  KILLED    a test of that SC failed: the SC's own tests protect it.
  CAUGHT    only tests of OTHER SCs failed: you were lucky, not protected.
  SURVIVED  every test still passed.

For each mutation it also lists the tests NAMED for that SC that still pass.
Read them: does one of them claim to check the thing that was just deleted?

Usage:
  uv run tools/break_it.py          # list the mutations
  uv run tools/break_it.py M1       # run one
  uv run tools/break_it.py all      # run them all
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MUTATIONS = {
    "M1": ("SC2", "Delete the reserve: land with anything above 0 Wh",
           "feasible = left >= RESERVE_FRACTION * BATTERY_WH",
           "feasible = left >= 0"),
    "M2": ("SC4", "Forget that the wind turns: headwind on the way back too",
           "back = leg_energy_wh(distance_km, 0.0, -headwind_ms)",
           "back = leg_energy_wh(distance_km, 0.0, headwind_ms)"),
    "M3": ("SC3", "Refuse a parcel of exactly 3.0 kg",
           "if payload_kg > MAX_PAYLOAD_KG:",
           "if payload_kg >= MAX_PAYLOAD_KG:"),
    "M4": ("SC1", "Forget the parcel on the way out",
           "out = leg_energy_wh(distance_km, payload_kg, headwind_ms)",
           "out = leg_energy_wh(distance_km, 0.0, headwind_ms)"),
    "M5": ("SC1", "Keep the parcel on the way back",
           "back = leg_energy_wh(distance_km, 0.0, -headwind_ms)",
           "back = leg_energy_wh(distance_km, payload_kg, -headwind_ms)"),
}


def run_tests(old=None, new=None):
    """Copy the repo to a temporary folder, optionally put one bug in it, run the tests there.

    Returns (returncode, output, {test id: "PASSED" or "FAILED"}), or None if the bug cannot be applied.
    """
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache"))
        if old is not None:
            source = (copy / "drone.py").read_text(encoding="utf-8")
            if source.count(old) != 1:
                return None
            (copy / "drone.py").write_text(source.replace(old, new), encoding="utf-8")
        result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rA", "-p", "no:cacheprovider", "tests"],
                                cwd=copy, capture_output=True, text=True)
    outcomes = dict((test, status) for status, test in
                    re.findall(r"^(PASSED|FAILED) (\S+?)(?: - .*)?$", result.stdout, flags=re.MULTILINE))
    return result.returncode, result.stdout + result.stderr, outcomes


def named_for(test_id, sc):
    """Is this test named for this SC? 'tests/x.py::test_sc2_reserve[1]' is named for SC2."""
    return test_id.split("::")[-1].startswith(f"test_{sc.lower()}_")


def run_mutation(key):
    sc, what, old, new = MUTATIONS[key]
    run = run_tests(old, new)
    print(f"{key} [{sc}] {what}")
    print(f"    - {old}")
    print(f"    + {new}")
    if run is None:
        print("    cannot apply: drone.py has changed.\n")
        return "ERROR"
    returncode, output, outcomes = run
    failed = [t for t, s in outcomes.items() if s == "FAILED"]
    own_failed = [t for t in failed if named_for(t, sc)]
    own_passed = [t for t, s in outcomes.items() if s == "PASSED" and named_for(t, sc)]
    if returncode != 0 and not failed:
        print("    ERROR: the tests did not run.\n" + output)
        return "ERROR"
    if own_failed:
        verdict = "KILLED"
        print(f"    KILLED by its own {sc} tests:")
    elif failed:
        verdict = "CAUGHT"
        print(f"    CAUGHT only by tests of other SCs. No {sc} test noticed. Failed:")
    else:
        verdict = "SURVIVED"
        print("    SURVIVED: every test still passes.")
    for test in failed:
        print(f"      x {test}")
    if own_passed:
        print(f"    {sc} tests that still pass, with this bug in the code:")
        for test in own_passed:
            print(f"      . {test}")
    print()
    return verdict


def main(argv):
    if not argv:
        print(__doc__)
        for key, (sc, what, _, _) in MUTATIONS.items():
            print(f"  {key} [{sc}] {what}")
        return 0
    keys = list(MUTATIONS) if argv[0] == "all" else [a.upper() for a in argv]
    unknown = [k for k in keys if k not in MUTATIONS]
    if unknown:
        print(f"unknown mutation: {', '.join(unknown)}. Run without arguments to list them.")
        return 2
    baseline = run_tests()
    if baseline[0] != 0:
        print("The tests are not green BEFORE any mutation, so a red result would prove nothing.")
        print("Make `uv run pytest` pass first. Now:\n" + baseline[1][-2000:])
        return 2
    verdicts = {key: run_mutation(key) for key in keys}
    killed = sum(1 for v in verdicts.values() if v == "KILLED")
    print(f"{killed} of {len(keys)} mutations killed by their own SC's tests.")
    return 0 if killed == len(keys) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
