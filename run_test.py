#!/usr/bin/env python3
"""Smoke tests for leak_checker.py — run against the live HIBP APIs."""

import subprocess
import sys
import os

env = os.environ.copy()
env["PYTHONIOENCODING"] = "utf-8"


def run(description: str, args: list[str], expect_code: int = 0) -> None:
    print(f"=== {description} ===")
    r = subprocess.run(
        [sys.executable, "leak_checker.py", *args],
        env=env,
        capture_output=False,
        encoding="utf-8",
        errors="replace",
    )
    assert r.returncode == expect_code, (
        f"Expected exit code {expect_code}, got {r.returncode}"
    )
    print(f"\n[OK]  Exit code: {r.returncode}\n")


def main() -> None:
    # Password checks don't require an API key
    run("TEST 1: Password check (password123)", ["--password", "password123"], expect_code=0)
    run("TEST 2: Rare password (xK9#mZqL!vR2)", ["--password", "xK9#mZqL!vR2"], expect_code=0)
    run("TEST 3: Help flag", ["--help"], expect_code=0)

    # Email check requires HIBP_API_KEY — skip when absent
    import os
    if os.environ.get("HIBP_API_KEY"):
        run("TEST 4: Email check (test@test.com)", ["--email", "test@test.com"], expect_code=0)
    else:
        print("[SKIP] Email test — no HIBP_API_KEY set")

    print("\nAll smoke tests passed!")


if __name__ == "__main__":
    main()
