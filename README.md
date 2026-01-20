# sample service

L'objectif de ce service est de servir de base aux futurs développements. 
Il fournit une structure simple et claire pour démarrer rapidement un nouveau projet.

## 🧪 Quality & CI Standards

This project enforces code quality through automated checks, both locally and in CI.

### 🔍 What is checked on each Pull Request

All Pull Requests are automatically verified using GitHub Actions.  
The following quality gates are applied:

- 🧹 **Linting (ruff)**  
  Ensures clean, consistent, and modern Python code.

- 🔐 **Security (bandit)**  
  Detects common security issues and unsafe patterns.

- 🧠 **Code complexity (radon)**  
  Enforces maintainable code:
  - Average complexity ≤ **7**
  - Maximum complexity ≤ **10**

- 📊 **Test coverage**  
  Ensures sufficient test coverage on business logic:
  - Minimum coverage: **80%**
  - Measured on `core/` and `adapters/`

- 🧬 **Type checking (mypy)**  
  Static type analysis is performed to detect potential bugs.
  > ⚠️ Type checking is **informational** and does not block the PR.

---

### 💻 Local development setup

To run the same quality checks locally, a Python virtual environment is recommended.

#### 1. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows, activate the environment using:
```bash
Git Bash: source .venv/Scripts/activate

PowerShell: .venv\Scripts\Activate.ps1
```

#### 2. Install development dependencies

```bash
pip install -r dev-requirements.txt -r requirements-dev.txt
```

requirements-dev.txt contains all tooling required for:
- testing
- linting
- security checks
- code quality analysis

#### 3. Enable pre-commit hooks
This project uses pre-commit to catch common issues before code is committed.

Install the Git hooks locally:
```bash
pre-commit install
```
#### 4. Run quality checks

```bash
make precommit   # Fast checks (lint, types, security)
make quality     # Full quality gate (CI equivalent)
```

### 🎯 Important notes

pre-commit hooks are local only and can be bypassed using --no-verify.

If you want pre-commit hooks to run when committing from an IDE, you must use a Linux-based git executable.
For example, in PyCharm:
- Go to Settings > Version Control > Git
- Change the Git executable path to point to a Linux git binary (for example via WSL).

This ensures that pre-commit hooks run in the same environment as the project tooling.

If you need to temporarily disable pre-commit hooks when committing from an IDE, this can be done directly from the IDE settings.
For example, in PyCharm:
- Open the Commit window
- Click on the settings / options icon (⚙️)

Uncheck the option:
- Run Git hooks
