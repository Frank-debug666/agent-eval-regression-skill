"""Deterministic command evaluation engine."""

import json
import subprocess
import tempfile
import time
from pathlib import Path


def load_cases(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("用例文件根节点必须是数组。")
    return data


def run_case(case: dict, base_dir: Path) -> dict:
    timeout = int(case.get("timeout_seconds", 30))
    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="agent-eval-") as temporary:
        workdir = base_dir if case.get("use_base_dir", True) else Path(temporary)
        try:
            result = subprocess.run(
                case["command"],
                cwd=workdir,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            timed_out = False
        except subprocess.TimeoutExpired as error:
            result = None
            timed_out = True
            stdout = error.stdout or ""
            stderr = error.stderr or ""

        duration = time.perf_counter() - started
        checks = []
        expected_exit = int(case.get("expected_exit_code", 0))
        actual_exit = None if timed_out else result.returncode
        checks.append({"name": "exit_code", "passed": actual_exit == expected_exit, "expected": expected_exit, "actual": actual_exit})
        stdout = stdout if timed_out else result.stdout
        stderr = stderr if timed_out else result.stderr

        for text in case.get("stdout_contains", []):
            checks.append({"name": f"stdout_contains:{text}", "passed": text in stdout})
        for relative in case.get("required_files", []):
            checks.append({"name": f"required_file:{relative}", "passed": (workdir / relative).exists()})
        for relative in case.get("forbidden_files", []):
            checks.append({"name": f"forbidden_file:{relative}", "passed": not (workdir / relative).exists()})
        for rule in case.get("file_contains", []):
            path = workdir / rule["path"]
            passed = path.exists() and rule["text"] in path.read_text(encoding="utf-8", errors="replace")
            checks.append({"name": f"file_contains:{rule['path']}", "passed": passed})

        return {
            "id": case["id"],
            "description": case.get("description", ""),
            "passed": not timed_out and all(check["passed"] for check in checks),
            "timed_out": timed_out,
            "duration_seconds": round(duration, 4),
            "checks": checks,
            "stdout": stdout[-2000:],
            "stderr": stderr[-2000:],
        }


def run_suite(cases: list[dict], base_dir: Path) -> dict:
    results = [run_case(case, base_dir) for case in cases]
    passed = sum(item["passed"] for item in results)
    return {
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "success_rate": passed / len(results) if results else 0,
        "total_duration_seconds": round(sum(item["duration_seconds"] for item in results), 4),
        "results": results,
    }

