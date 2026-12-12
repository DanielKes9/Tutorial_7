# Tutorial_7: SkyDrop delivery planner

A small drone-delivery planner. `docs/spec.md` is the source of truth.

## Commands

- Set up: `uv sync`
- Run the program: `uv run drone.py --distance 10 --payload 2`
- All tests: `uv run pytest`
- Only unit tests: `uv run pytest tests/unit`
- Only functional tests: `uv run pytest tests/functional`
- Lint: `uv run flake8 .`

## Rules

- Read `docs/spec.md` before you change `drone.py`. If the code and the spec disagree, stop and tell me. Do not
  decide which one is right.
- Never edit, delete or skip a committed test in `tests/`. If a test fails, fix the code, not the test.
  You may add a new test file only when the task asks for it.
- Never change the drone constants (`BATTERY_WH`, `RESERVE_FRACTION`, ...) unless the spec changed.
- Run everything with `uv run`. Never use pip.
- Python standard library only in `drone.py`. Do not add dependencies.
- When you report a number, say which command printed it. Never compute a number in your head.
- Do not push. Do not change `.github/`.
