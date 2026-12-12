# Tutorial 7: Tests, from the spec

Practice repository for the Week 7 exercise of *AI Fluency and Agentic Methods for Engineers* (00560413, Technion).
Fork it, clone your fork, and follow the slides on the
[course tutorials page](https://technionaifluency.github.io/www/tutorials/).

## The story

SkyDrop delivers parcels by drone. Before every flight, a dispatcher asks: **can the drone make this delivery and
come back with its reserve?** `drone.py` answers. The rules it must follow are in [`docs/spec.md`](docs/spec.md),
each with an ID: SC1, SC2, ...

```bash
uv sync
uv run drone.py --distance 10 --payload 2
uv run pytest
```

## What is here

| Path | What it is for |
| --- | --- |
| `docs/spec.md` | The spec: goal, non-goals, anti-goals, constraints, boundary, success criteria SC1–SC6. |
| `drone.py` | The planner. SC1–SC5 are built. SC6 (`max_distance_km`) is not: you build it, tests first. |
| `tests/unit/` | Unit tests: one function, no program run. |
| `tests/functional/` | Functional tests: run the real program, like a user. |
| `evals/` | An eval: score how often an **agent** answers dispatcher questions correctly. It has its own tutorial. |
| `tools/break_it.py` | Break a mechanism on purpose, and see which test notices. |
| `extras/ci/ci.yml` | Optional, not used in class: a CI workflow that runs these tests on GitHub (as in Tutorial 3). |
| `.github/hooks/` | A hook, already installed: the agent may read every test, but not change a committed one. |
| `docs/disclosure.md` | Your AI-usage line for this session. |

## The three parts

1. **Unit and functional tests (demo).** Run the unit tests and the functional tests. Put in a bug, and see which
   tests notice.
2. **Tests from the spec (practice).** On a branch `sc6-max-distance`, write unit tests for SC6 from the spec and
   watch them fail. Then write a functional test from the SC2 table. Commit the tests before any code exists.
3. **Let the agent make it green.** Start Copilot with `copilot --sandbox`. It writes `max_distance_km` until your tests
   pass. `AGENTS.md` asks it not to change your tests, and the hook blocks it if it tries. `git diff` is your last check.

At the end: add your line to `docs/disclosure.md`, commit, and publish your branch.

Early? `uv run tools/break_it.py all` puts 5 bugs in a copy of the repo and shows which ones the tests catch.

**If `uv run` fails inside Copilot** with `No module named 'encodings'`, the sandbox cannot read uv's Python. Run this once
in your own terminal, then start Copilot again (it is the read-only door from Tutorial 5):

```bash
copilot config sandbox.userPolicy.filesystem.readonlyPaths "$HOME/.local/share/uv"
```

Then do the same for your own project: tests derived from your `docs/spec.md`, at least one unit and one functional.
