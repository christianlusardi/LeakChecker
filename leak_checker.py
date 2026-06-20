#!/usr/bin/env python3
"""
Leak Checker — Check if an email or password appears in leaked databases.

Uses the public Have I Been Pwned (HIBP) APIs:
  • Breached Account API     → check if an email appears in known breaches
  • Pwned Passwords (K-Anonymity) → check if a password has been leaked
    without ever sending the plaintext password (only SHA-1 hash range query).

Usage:
    python leak_checker.py --email user@example.com
    python leak_checker.py --password "myPassword123"
    python leak_checker.py --email user@example.com --password "myPassword123"
"""

import argparse
import getpass
import hashlib
import os
import sys
from pathlib import Path
from urllib.parse import quote as url_quote

import requests

# ── Constants ──────────────────────────────────────────────────────
HIBP_BASE = "https://haveibeenpwned.com/api/v3"
PW_RANGE  = "https://api.pwnedpasswords.com/range"
HEADERS   = {
    "User-Agent": "leak-checker-script/1.0",
    "hibp-package-name": "leak-checker-script",
}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)


# ── Helpers ────────────────────────────────────────────────────────
def _check_response(resp: requests.Response) -> int | None:
    """Return None on HTTP errors (with a printed message).

    Returns the status code on success, so 404 can be handled by the caller.
    Exits on 429 (rate limit) or any other non-2xx error.
    """
    if resp.status_code == 429:
        print("⚠️  Too many requests. Wait a few minutes and try again.")
        sys.exit(1)

    if resp.status_code != 200:
        # Return the code so callers can special-case 404, etc.
        return resp.status_code

    return None


# ── Email ──────────────────────────────────────────────────────────
def check_email(email: str) -> None:
    """Check if the email appears in known breaches on HIBP."""
    print(f"\n{'='*60}")
    print(f"  🔍  Checking email: {email}")
    print(f"{'='*60}")

    resp = SESSION.get(f"{HIBP_BASE}/breachedaccount/{url_quote(email, safe='')}", timeout=15)

    if resp.status_code == 404:
        print("✅  Good news! This email is not associated with any known breach.")
        return

    err = _check_response(resp)
    if err is not None:
        print(f"❌ API error ({err})")
        sys.exit(1)

    breaches = resp.json()
    print(f"\n🚨  Found in {len(breaches)} breach(es):\n")

    for i, b in enumerate(breaches, 1):
        name   = b.get("Name", "Unknown")
        domain = b.get("Domain", "?")
        date   = (b.get("BreachDate") or "?")[:10]
        type_  = (b.get("Description") or "")[:120]
        print(f"  {i:>3}. {name}")
        print(f"      Domain: {domain}  |  Breach date: {date}")
        if type_:
            print(f"      {type_}")
        print()


# ── Password (K-Anonymity) ────────────────────────────────────────
def _sha1(text: str) -> str:
    """Compute the uppercase SHA-1 hash."""
    return hashlib.sha1(text.encode("utf-8")).hexdigest().upper()


def check_password(password: str) -> None:
    """Check if the password exists in the Pwned Passwords database.

    Uses the K-Anonymity protocol: sends only the first 5 characters of the hash,
    receives all hashes sharing that prefix, and compares locally.
    The plaintext password never leaves the local terminal.
    """
    print(f"\n{'='*60}")
    print(f"  🔍  Checking password: {'*' * len(password)}")
    print(f"{'='*60}")

    full_hash = _sha1(password)
    prefix    = full_hash[:5]
    suffix    = full_hash[5:]

    resp = SESSION.get(f"{PW_RANGE}/{prefix}", timeout=15)

    err = _check_response(resp)
    if err is not None:
        print(f"❌ API error ({err})")
        sys.exit(1)

    # Look for our hash among the range results
    found = False
    count = 0
    for line in resp.text.splitlines():
        parts = line.strip().split(":")
        if len(parts) == 2 and parts[0] == suffix:
            try:
                count = int(parts[1])
            except ValueError:
                pass
            else:
                found = True
                break

    print()
    if found:
        print(f"🚨  WARNING: this password was found {count:,} times in leaks!")
        print("   → Change it immediately on all accounts where you use it.")
    else:
        print("✅  This password does not appear in any known leak.")
    print()


# ── Main ───────────────────────────────────────────────────────────
def main() -> None:
    # Force UTF-8 on stdout to avoid crashes on Windows (cp1252)
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="Check if an email or password appears in leaked databases.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Data provided by Have I Been Pwned (haveibeenpwned.com)",
    )
    parser.add_argument("--email", help="Email to check")
    parser.add_argument("--password", "-p", help="Password to check (or use stdin with -)", dest="pw_input")
    parser.add_argument("--api-key", help="HIBP API key (required for email check, or set HIBP_API_KEY env var)")

    args = parser.parse_args()

    if not args.email and not args.pw_input:
        parser.print_help()
        sys.exit(1)

    # Read password from stdin if "-" is passed, otherwise take it directly as an argument
    password = args.pw_input
    if password == "-":
        password = getpass.getpass("Enter password (not visible): ").strip()

    # API key: accept CLI argument or HIBP_API_KEY environment variable
    api_key = args.api_key or os.environ.get("HIBP_API_KEY", "")

    print("=" * 50)
    print("  LOCK: LEAK CHECKER")
    print("=" * 50)

    if args.email:
        if not api_key:
            print("❌  --api-key or HIBP_API_KEY is required for email check.")
            sys.exit(1)
        SESSION.headers["Authorization"] = f"Bearer {api_key}"
        check_email(args.email)

    if password:
        check_password(password)


if __name__ == "__main__":
    main()
