> **Disclaimer:** This project is purely a stylistic exercise created to evaluate the local reasoning capabilities of the [Qwen3.6 27B](https://github.com/QwenLM/Qwen3.6-27B) LLM running on a desktop PC equipped with an NVIDIA RTX 3090. The model was driven via [Claude Code](https://claude.ai/code) as the orchestration interface — think of it as a proof-of-concept showcasing local-first AI-assisted development.

# 🔐 Leak Checker

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A lightweight CLI tool that checks if an **email address** or **password** has been exposed in known data breaches, powered by the [Have I Been Pwned](https://haveibeenpwned.com) (HIBP) APIs.

| Feature | API Used | Privacy |
|---|---|---|
| **Email check** | Breached Account API v3 | Email sent to HIBP |
| **Password check** | Pwned Passwords (K-Anonymity) | Only first 5 chars of SHA-1 hash are sent — the password never leaves your machine |

## ✨ Features

- **Email breach lookup** — discover which breaches an email address appears in, with breach name, date, and description.
- **Password leak detection** — check if a password has been exposed using the privacy-preserving K-Anonymity (SHA-1 range query) protocol.
- **Combined checks** — verify both email and password in a single run.
- **Error handling** — graceful handling of API errors, rate limits (429), and not-found responses.
- **Cross-platform** — works on Windows, macOS, and Linux with UTF-8 output support.

## 📋 Requirements

- **Python 3.12+**
- `requests` library (`pip install requests`)
- **HIBP API key** (required for email checks) — get one at [haveibeenpwned.com/Account/APIKey](https://haveibeenpwned.com/Account/APIKey) (free tier available)

> **Note:** Password checks do **not** require an API key.

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/leak-checker.git
cd leak-checker

# Install dependencies
pip install requests
```

## 💡 Usage

### Check an Email

```bash
python leak_checker.py --email "user@example.com" --api-key "YOUR_API_KEY"
```

**Example output — clean:**
```
==================================================
  🔍  Checking email: user@example.com
==================================================
✅  Clean! This email is not associated with any known breach.
```

**Example output — breached:**
```
==================================================
  🔍  Checking email: user@example.com
==================================================

🚨  Found in 2 breach(es):

    1. Adobe
        Domain: example.com  |  Breach date: 2013-10-04
        Adobe discover that hackers obtained answers to their security questions...

    2. CanonMembers
        Domain: example.com  |  Breach date: 2020-10-29
        ...
```

### Check a Password

```bash
python leak_checker.py --password "mySecretPassword123"
```

**Example output — exposed:**
```
==================================================
  🔍  Checking password: ***************
==================================================

🚨  ATTENTION: this password was found 284,561 times in leaks!
   → Change it immediately on every account where you use it.
```

**Example output — clean:**
```
==================================================
  🔍  Checking password: ***************
==================================================

✅  This password is not found in any known leak.
```

### Check Both Email and Password

```bash
python leak_checker.py \
  --email "user@example.com" \
  --password "mySecretPassword123" \
  --api-key "YOUR_API_KEY"
```

### CLI Reference

| Argument | Alias | Description |
|---|---|---|
| `--email <address>` | — | Email address to check against breach database |
| `--password <text>` | `-p` | Password to check against leaked passwords database |
| `--api-key <key>` | — | HIBP API key (required for email checks) |

> If neither `--email` nor `--password` is provided, the help message is displayed.

## 🔬 How It Works

### Email Check (Breached Account API)

Sends a `GET` request to `haveibeenpwned.com/api/v3/breachedaccount/<email>` and parses the returned list of breaches, displaying name, domain, date, and description for each.

### Password Check (K-Anonymity Protocol)

1. Computes the **SHA-1 hash** of the password locally.
2. Sends only the **first 5 characters** (prefix) of the hash to `api.pwnedpasswords.com/range/<prefix>`.
3. Receives a list of all hash suffixes + occurrence counts that share that prefix.
4. Compares the remaining **40 characters** (suffix) locally — **the password or full hash never leaves your machine**.

This is the same [K-Anonymity protocol](https://blog.haveibeenpwned.com/2016/01/introducing-pwned-passwords.html) recommended by Troy Hunt to ensure privacy.

## 🧪 Running Tests

```bash
python run_test.py
```

Runs four automated test scenarios:
1. Email breach lookup (`test@test.com`)
2. Common password check (`password123`)
3. Unique password check (`xK9#mZqL!vR2`)
4. Help output display

## 📁 Project Structure

```
├── leak_checker.py   # Main script — email & password checking logic
├── run_test.py       # Automated test runner (4 test scenarios)
├── CLAUDE.md         # Project context for AI assistants
└── README.md         # This file
```

## ⚠️ Important Notes

- **API Key:** The HIBP Breached Account API requires an API key since 2024. Register for free at [haveibeenpwned.com](https://haveibeenpwned.com/Account/APIKey).
- **Rate Limiting:** Both APIs enforce rate limits. A `429` response means you should wait a few minutes before retrying.
- **Password Safety:** This tool never stores, logs, or transmits passwords in plaintext. The K-Anonymity protocol ensures only a hash prefix is sent over the network.
- **UTF-8 Output:** stdout/stderr are explicitly configured to UTF-8 to avoid encoding issues on Windows (cp1252).

## 📜 License

MIT — see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- [Have I Been Pwned](https://haveibeenpwned.com) by Troy Hunt for providing free, privacy-respecting breach data APIs.
- [Pwned Passwords K-Anonymity Protocol](https://blog.haveibeenpwned.com/2016/01/introducing-pwned-passwords.html)

---

> 🔒 **Stay safe online.** If your password appears in a breach, change it immediately on every account where you use it — and enable two-factor authentication.
