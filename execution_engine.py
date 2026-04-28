import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass


TIMEOUT_SECONDS = 10


@dataclass
class ExecutionResult:
    stdout: str
    stderr: str
    returncode: int
    success: bool
    timed_out: bool = False


def execute_python(code: str) -> ExecutionResult:
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(code)
        tmp_path = f.name

    try:
        result = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        return ExecutionResult(
            stdout=result.stdout[:5000],
            stderr=result.stderr[:5000],
            returncode=result.returncode,
            success=result.returncode == 0,
        )
    except subprocess.TimeoutExpired:
        return ExecutionResult("", f"Timed out after {TIMEOUT_SECONDS}s", -1, False, True)
    except Exception as e:
        return ExecutionResult("", str(e), -1, False)
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


def execute_javascript(code: str) -> ExecutionResult:
    try:
        subprocess.run(["node", "--version"], capture_output=True, timeout=3)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ExecutionResult(
            "", "Node.js not installed. Install Node.js to run JavaScript.", -1, False
        )

    with tempfile.NamedTemporaryFile(mode="w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(code)
        tmp_path = f.name

    try:
        result = subprocess.run(
            ["node", tmp_path],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
        return ExecutionResult(
            stdout=result.stdout[:5000],
            stderr=result.stderr[:5000],
            returncode=result.returncode,
            success=result.returncode == 0,
        )
    except subprocess.TimeoutExpired:
        return ExecutionResult("", f"Timed out after {TIMEOUT_SECONDS}s", -1, False, True)
    except Exception as e:
        return ExecutionResult("", str(e), -1, False)
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


def execute_code(code: str, language: str) -> ExecutionResult:
    if language == "python":
        return execute_python(code)
    if language == "javascript":
        return execute_javascript(code)
    return ExecutionResult("", f"Unsupported language: {language}", -1, False)
