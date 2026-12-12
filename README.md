
# 🧪 Darkelf Pytests

**Official centralized pytest suite for the Darkelf Labs ecosystem.**

Darkelf Pytests provides automated testing for Darkelf Labs projects including:

- 🌑 Darkelf Shadow
- 🍫 Darkelf Cocoa
- 🛡️ Darkelf SecureAudit
- 🔒 Darkelf Dependency Guardian
- 🔍 Future Darkelf projects

---

# Features

- ✅ Unit tests
- ✅ Integration tests
- ✅ Regression tests
- ✅ Security validation
- ✅ CLI testing
- ✅ Sample project testing
- ✅ GitHub Actions support
- ✅ Coverage reporting

---

# Repository Layout

```text
Darkelf-Pytests/
│
├── tests/
│   ├── test_secureaudit.py
│   ├── test_dependency_guardian.py
│   ├── test_shadow.py
│   ├── test_cocoa.py
│   └── data/
│
├── pytest.ini
├── pyproject.toml
├── README.md
├── requirements.txt
└── .github/
```

---

# Installation

```bash
git clone https://github.com/Darkelf-Labs/Darkelf-Pytests.git

cd Darkelf-Pytests

python -m pip install -e .
```

---

# Run All Tests

```bash
pytest
```

---

# Run Individual Test Suites

Darkelf Cocoa

```bash
pytest -m cocoa
```

Darkelf Shadow

```bash
pytest -m shadow
```

Darkelf SecureAudit

```bash
pytest -m secureaudit
```

Dependency Guardian

```bash
pytest -m dependencyguardian
```

---

# Coverage

```bash
pytest --cov
```

---

# GitHub Actions

This repository is designed to work with GitHub Actions.

Every push or pull request can automatically:

- execute pytest
- collect coverage
- verify CLI behavior
- validate expected outputs
- detect regressions

---

# License

LGPL-3.0-or-later

---

# Darkelf Labs

Privacy-first software engineered for security research, defensive development, and modern browser technologies.

# Darkelf-Pytests
Integration and regression test suite for the Darkelf ecosystem.


---

## Version 2.0.0 — Hybrid Native Integration

Darkelf Pytests now includes dedicated integration testing for
the hybrid Python, Rust and C++ architecture introduced in
Darkelf Shadow CE 7.1.11 and Darkelf Native 4.4.0.

### Native test coverage

- Mandatory native backend and version alignment
- Native network filtering
- Cosmetic filtering
- Subscription cache integrity
- Subscription URL security
- Script Shield policy
- Sentinel state management
- Native cryptographic reference vectors
- Native observation accounting
- Qt window and toolbar fallback behavior
- Optional production C++ bridge activation
- Existing View Source security regressions

### Dedicated native CI

Shadow is tested separately on macOS ARM64 with CPython 3.14.

The native workflow builds the Rust extension directly from
the checked-out Shadow source and runs Cargo validation,
Clippy, Cargo Audit, native smoke tests and pytest.

### Local testing

Run Shadow tests:

    python -m pytest -m shadow

Run mandatory native backend tests:

    python -m pytest -m native

Run Qt bridge fallback tests:

    python -m pytest -m cpp

Require production C++ bridge activation:

    DARKELF_REQUIRE_CPP=1 python -m pytest -m cpp

The production C++ tests require the actual compatible Qt
bridge libraries and macOS ARM64 environment.

Standard CI does not certify the custom QtWebEngine runtime,
Touch ID, notarization or packaged DMG sandbox behavior.

Python coverage reports do not measure Rust or C++ coverage.
