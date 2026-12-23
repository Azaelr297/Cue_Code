import subprocess
import sys
from textwrap import dedent


def test_testclient_does_not_use_deprecated_httpx_fallback() -> None:
    script = dedent(
        """
        import warnings

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            from fastapi.testclient import TestClient

        deprecated_httpx_warnings = [
            warning
            for warning in caught
            if warning.category.__module__.startswith("starlette.")
            and "httpx" in str(warning.message).lower()
            and "deprecated" in str(warning.message).lower()
        ]
        if deprecated_httpx_warnings:
            messages = "; ".join(
                str(warning.message) for warning in deprecated_httpx_warnings
            )
            raise AssertionError(
                "Starlette TestClient emitted a deprecated httpx fallback: "
                + messages
            )
        """
    )
    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
