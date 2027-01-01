---
applyTo: "tests/**"
---

# Tests

- Hermetic: emulator (`start_emulator`, `tests/harness.py`) or `mock_modbus_unit`, loopback only. Never point a test at a real heat pump.
- Every module sets `pytestmark` to a class from `TEST_CLASSES` in `tests/conftest.py` (e.g. `pytest.mark.writes` for write paths).
- Fork tests live in their own files (e.g. `tests/test_write_guard.py`). The owner's library and plant take precedence: when a fork register change (e.g. issue-31) shifts facts in David's tests or regenerates a firmware profile, update only the affected expected values, minimally, with a comment naming the issue and owner decision. Never weaken, skip or delete a check to make a change pass; regenerate profiles only with `scripts/probe_to_profile.py` and a probe supplement.
- Control time in write-guard tests by monkeypatching `genesis_wp.write_guard._monotonic`, never by sleeping.
- Assert on what reached the wire (`unit.on_write`, `emu.writes`), not only on return values.
