# Import the pins before pytest or any test module imports numpy.
import cvvbench  # noqa: F401

import os

import pytest

from cvvbench.data.frozen import FrozenInputError

ALLOW_MISSING_FROZEN = bool(os.environ.get("CVVBENCH_ALLOW_MISSING_FROZEN"))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """CI without the frozen vertex sets (hosted runner): a test that fails ONLY because a frozen input is absent is
    reported as skipped, with the reason. Opt-in (CVVBENCH_ALLOW_MISSING_FROZEN=1); a SHA mismatch still fails."""
    rep = yield
    r = rep.get_result()
    if (ALLOW_MISSING_FROZEN and r.failed and call.excinfo is not None
            and call.excinfo.errisinstance(FrozenInputError) and "not found" in str(call.excinfo.value)):
        r.outcome = "skipped"
        r.longrepr = (str(item.path), item.location[1] or 0, f"Skipped: frozen input absent ({call.excinfo.value})")
