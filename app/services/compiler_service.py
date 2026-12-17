"""Server-side Java execution API proxy (never runs user Java code on the Flask host)."""
import re
import time
import requests
from flask import current_app

PUBLIC_CLASS_RE = re.compile(r"\bpublic\s+class\s+([A-Za-z_][A-Za-z0-9_]*)")
ANY_CLASS_RE = re.compile(r"\bclass\s+([A-Za-z_][A-Za-z0-9_]*)")


def detect_java_filename(source_code: str) -> str:
    """Detect the Java primary class name so compilation succeeds even if not named Main."""
    match = PUBLIC_CLASS_RE.search(source_code)
    if match:
        return f"{match.group(1)}.java"
    match_any = ANY_CLASS_RE.search(source_code)
    if match_any:
        return f"{match_any.group(1)}.java"
    return "Main.java"


def execute_java_code(source_code: str, stdin_data: str = "") -> dict:
    """
    Execute Java code using the configured remote sandboxed compiler API.
    Supports: piston_compatible (e.g., OnlineCompiler.io / self-hosted Piston), judge0, wandbox.
    """
    if not source_code or not source_code.strip():
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": 0,
            "provider": current_app.config.get("COMPILER_PROVIDER", "none"),
            "error_message": "Java source code cannot be empty.",
        }

    if len(source_code.encode("utf-8")) > 32768:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": 0,
            "provider": current_app.config.get("COMPILER_PROVIDER", "none"),
            "error_message": "Source code exceeds the 32 KB limit.",
        }

    provider = current_app.config.get("COMPILER_PROVIDER", "piston_compatible")
    timeout = int(current_app.config.get("COMPILER_TIMEOUT_SECONDS", 12))
    filename = detect_java_filename(source_code)
    started = time.perf_counter()

    if provider == "piston_compatible":
        return _run_piston_compatible(source_code, filename, stdin_data, timeout, started)
    if provider == "judge0":
        return _run_judge0(source_code, stdin_data, timeout, started)
    if provider == "wandbox":
        return _run_wandbox(source_code, stdin_data, timeout, started)

    return {
        "ok": False,
        "stdout": "",
        "stderr": "",
        "compile_output": "",
        "exit_code": 1,
        "execution_time_ms": 0,
        "provider": provider,
        "error_message": f"Unknown compiler provider '{provider}'.",
    }


def _run_piston_compatible(
    source_code: str, filename: str, stdin_data: str, timeout: int, started: float
) -> dict:
    api_url = current_app.config.get("COMPILER_API_URL", "").strip()
    api_key = current_app.config.get("COMPILER_API_KEY", "").strip()
    java_version = current_app.config.get("COMPILER_JAVA_VERSION", "17")

    if not api_url:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": 0,
            "provider": "piston_compatible",
            "error_message": "COMPILER_API_URL is not configured.",
        }

    if "emkc.org" in api_url and not api_key:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": 0,
            "provider": "piston_compatible",
            "error_message": (
                "The public Piston API (emkc.org) requires a whitelist API key as of Feb 2026. "
                "Configure COMPILER_API_URL & COMPILER_API_KEY (e.g. OnlineCompiler.io free tier) "
                "or self-host Piston."
            ),
        }

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "language": "java",
        "version": str(java_version),
        "files": [{"name": filename, "content": source_code}],
        "stdin": stdin_data or "",
    }

    try:
        resp = requests.post(api_url, json=payload, headers=headers, timeout=timeout)
    except requests.RequestException as exc:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": int((time.perf_counter() - started) * 1000),
            "provider": "piston_compatible",
            "error_message": f"Compiler service unreachable: {exc}",
        }

    elapsed_ms = int((time.perf_counter() - started) * 1000)
    if resp.status_code == 401:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": elapsed_ms,
            "provider": "piston_compatible",
            "error_message": (
                "Compiler API returned 401 Unauthorized. Check COMPILER_API_KEY in your .env file."
            ),
        }
    if not (200 <= resp.status_code < 300):
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": elapsed_ms,
            "provider": "piston_compatible",
            "error_message": f"Compiler API error ({resp.status_code}): {resp.text[:240]}",
        }

    data = resp.json()
    compile_stage = data.get("compile") or {}
    run_stage = data.get("run") or {}
    compile_err = (compile_stage.get("stderr") or compile_stage.get("output") or "").strip()
    compile_code = compile_stage.get("code", 0)

    stdout = run_stage.get("stdout") or ""
    stderr = run_stage.get("stderr") or ""
    exit_code = run_stage.get("code")
    if exit_code is None:
        exit_code = compile_code if compile_code is not None else 0

    return {
        "ok": (compile_code in (0, None)) and (exit_code == 0),
        "stdout": stdout,
        "stderr": stderr,
        "compile_output": compile_err if compile_code not in (0, None) else "",
        "exit_code": exit_code,
        "execution_time_ms": elapsed_ms,
        "provider": "piston_compatible",
        "error_message": "",
    }


def _run_judge0(source_code: str, stdin_data: str, timeout: int, started: float) -> dict:
    api_url = current_app.config.get("JUDGE0_API_URL", "").strip()
    api_key = current_app.config.get("JUDGE0_API_KEY", "").strip()
    api_host = current_app.config.get("JUDGE0_API_HOST", "").strip()
    if not api_url:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": 0,
            "provider": "judge0",
            "error_message": "JUDGE0_API_URL is not configured.",
        }

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-RapidAPI-Key"] = api_key
    if api_host:
        headers["X-RapidAPI-Host"] = api_host

    try:
        resp = requests.post(
            f"{api_url}/submissions?base64_encoded=false&wait=true",
            json={"language_id": 62, "source_code": source_code, "stdin": stdin_data or ""},
            headers=headers,
            timeout=timeout,
        )
        elapsed_ms = int((time.perf_counter() - started) * 1000)
        if not (200 <= resp.status_code < 300):
            return {
                "ok": False,
                "stdout": "",
                "stderr": "",
                "compile_output": "",
                "exit_code": 1,
                "execution_time_ms": elapsed_ms,
                "provider": "judge0",
                "error_message": f"Judge0 error ({resp.status_code}): {resp.text[:240]}",
            }
        data = resp.json()
        status_id = (data.get("status") or {}).get("id", 0)
        return {
            "ok": status_id == 3,
            "stdout": data.get("stdout") or "",
            "stderr": data.get("stderr") or "",
            "compile_output": data.get("compile_output") or "",
            "exit_code": 0 if status_id == 3 else 1,
            "execution_time_ms": elapsed_ms,
            "provider": "judge0",
            "error_message": "" if status_id in (3, 6, 11) else (data.get("status") or {}).get("description", ""),
        }
    except requests.RequestException as exc:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": int((time.perf_counter() - started) * 1000),
            "provider": "judge0",
            "error_message": f"Judge0 unreachable: {exc}",
        }


def _run_wandbox(source_code: str, stdin_data: str, timeout: int, started: float) -> dict:
    try:
        resp = requests.post(
            "https://wandbox.org/api/compile.json",
            json={
                "code": source_code,
                "compiler": "openjdk-head",
                "stdin": stdin_data or "",
            },
            timeout=timeout,
        )
        elapsed_ms = int((time.perf_counter() - started) * 1000)
        if resp.status_code != 200:
            return {
                "ok": False,
                "stdout": "",
                "stderr": "",
                "compile_output": "",
                "exit_code": 1,
                "execution_time_ms": elapsed_ms,
                "provider": "wandbox",
                "error_message": f"Wandbox error ({resp.status_code}).",
            }
        data = resp.json()
        status = int(data.get("status", "1"))
        return {
            "ok": status == 0,
            "stdout": data.get("program_output") or "",
            "stderr": data.get("program_error") or "",
            "compile_output": data.get("compiler_error") or "",
            "exit_code": status,
            "execution_time_ms": elapsed_ms,
            "provider": "wandbox",
            "error_message": "",
        }
    except requests.RequestException as exc:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "compile_output": "",
            "exit_code": 1,
            "execution_time_ms": int((time.perf_counter() - started) * 1000),
            "provider": "wandbox",
            "error_message": f"Wandbox unreachable: {exc}",
        }
