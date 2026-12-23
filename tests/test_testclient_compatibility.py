import subprocess
import sys


def test_testclient_imports_without_deprecation_warnings() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-W",
            "error",
            "-c",
            "from fastapi.testclient import TestClient",
        ],
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
