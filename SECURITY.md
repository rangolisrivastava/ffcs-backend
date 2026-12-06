# Security & Repository Hygiene Policy

This document establishes mandatory security requirements and recommended controls for this **public** repository.

**Terminology:** Requirements using **MUST** or **MUST NOT** are mandatory. Items marked **RECOMMENDED** or **SHOULD** are best-practice controls to apply where supported by the repository's GitHub tier and workflow.

---

## 1. Non-Negotiable Security Principles

This repository enforces the following baseline rules across **all branches, commits, tags, releases, pull requests, and Git history**:

- **MUST NOT** contain hardcoded secrets of any kind.
- **MUST NOT** contain committed credentials or authentication material.
- **MUST NOT** contain personally identifiable information (PII).
- **MUST NOT** contain private student information.
- **MUST NOT** expose local machine information (such as local usernames or absolute filesystem paths).
- **MUST NOT** retain sensitive information anywhere in Git history.
- **MUST NOT** include credentials in source code, documentation, comments, logs, test fixtures, or configuration files.
- **MUST NOT** expose secrets through GitHub Actions, build logs, error messages, or debugging output.

These restrictions **MUST NOT** be weakened for convenience, testing, demonstrations, or local development.

---

## 2. Strictly Prohibited Content

Contributors **MUST NOT** commit or publish any of the following:

### Credentials & Authentication
- Passwords and login credentials
- API keys and access tokens
- OAuth credentials and refresh tokens
- SSH private keys
- Private certificates and signing keys
- Database credentials
- Session cookies and authentication tokens
- VTOP credentials or any other personal account credentials

### Personal & Private Information
- Student registration numbers
- Phone numbers and personal email addresses
- Home addresses
- Personal identification documents
- Private academic records
- Private user information
- Personal device identifiers when they can identify an individual

### Local Development Information
- `.env` files and local environment configurations
- IDE workspace settings containing private information or local paths
- Local databases containing real user data
- Logs containing credentials or personal information
- Backups, dumps, temporary files, and private exports
- Virtual environments and compiled files
- Machine-specific absolute paths and operating-system usernames

---

## 3. Environment Variable Policy

For the current architecture of this project:

- Contributors **MUST NOT** introduce environment variables.
- Contributors **MUST NOT** create `.env` files.
- Contributors **MUST NOT** introduce environment-variable loading libraries (e.g., `python-dotenv`) or configuration mechanisms without explicit authorization.
- Contributors **MUST NOT** hardcode secrets as an alternative to environment variables.
- Contributors **MUST NOT** include fake-looking credentials (e.g., realistic token patterns) that could be mistaken for real credentials or trigger false-positive secret alerts.

If a future architectural change genuinely requires environment variables, explicit authorization **MUST** be obtained first. Only after authorization may a `.env.example` file be added, and it **MUST** contain only non-sensitive variable names with empty values.

---

## 4. `.gitignore` Requirements

The repository **MUST** maintain a `.gitignore` file that excludes:

- Environment files (`.env`, `.env.*`)
- Python virtual environments (`venv/`, `.venv/`, `env/`)
- Compiled Python files and caches (`__pycache__/`, `*.pyc`, `*.pyo`, `.pytest_cache/`)
- IDE-specific private settings (`.vscode/`, `.idea/`, `*.swp`)
- Operating-system metadata (`.DS_Store`, `Thumbs.db`, `desktop.ini`)
- Logs and temporary files (`*.log`, `*.tmp`, `temp/`)
- Local databases and backups (`*.sqlite3`, `*.db`, `*.bak`, `*.dump`)
- Credentials and private configuration directories (`secrets/`, `*.pem`, `*.key`)

**Critical Limitation:** `.gitignore` **does not** protect or remove files that are already tracked by Git, nor does it guarantee security on its own. Contributors **MUST** verify tracked files before every public push.

---

## 5. Git History Security

Deleting a file or removing a secret in a newer commit **does not** remove it from previous commits. Anyone with read access to a public repository can inspect prior commits, branches, and tags.

Contributors **MUST**:
1. Perform an initial repository history scan before making the repository public.
2. Run secret scanning before every public release.
3. Review previous commits, branches, and tags for unintended files or sensitive strings.
4. Treat any exposed credential as **immediately compromised**.
5. Revoke or rotate exposed credentials immediately—deleting the file or rewriting history alone **does not** invalidate a leaked credential.
6. Perform appropriate Git history cleanup (e.g., `git filter-repo`) after an exposure.
7. Verify that sensitive information is no longer present in any accessible branch, tag, or commit.

---

## 6. Automated Security Scanning

The following tools are **RECOMMENDED** (and **MUST** be investigated whenever enabled and triggered):

| Tool | Purpose | When to Use |
| :--- | :--- | :--- |
| **GitHub Secret Scanning** | Detects known secret patterns in commits and repository history. | Enabled continuously in GitHub repository settings. |
| **GitHub Push Protection** | Blocks `git push` operations containing detected secrets before they reach GitHub. | Enabled continuously in GitHub repository settings (where available). |
| **Gitleaks** | Scans local files and full Git commit history for hardcoded secrets and high-entropy strings. | Run locally before initial publication and before major pushes. |
| **GitHub Dependabot** | Alerts maintainers to known vulnerabilities in Python dependencies (`requirements.txt`). | Enabled continuously in GitHub repository settings. |

**Important:** No automated scanning tool guarantees complete security or catches all custom secrets and PII. Manual review remains mandatory, and all detected findings **MUST** be investigated and resolved before publishing.

---

## 7. GitHub Security Configuration

To maintain safe public hosting without unnecessary complexity:

- **Repository Visibility (Mandatory):** Verify the repository's visibility setting intentionally matches its public release status before pushing.
- **Dependency Alerts (Recommended):** Enable Dependabot alerts for vulnerable packages.
- **Private Vulnerability Reporting (Recommended):** Enable GitHub Private Vulnerability Reporting so security issues can be disclosed privately.
- **Branch Protection (Recommended):** Protect the `main` branch against accidental force-pushes where supported.
- **GitHub Actions (Mandatory if workflows are added):**
  - Configure least-privilege `permissions` (e.g., `contents: read`) at the workflow level.
  - Never print, echo, or log sensitive values in CI/CD output.
  - Do not execute untrusted pull-request code in privileged workflow contexts (such as `pull_request_target` with checkout of PR code).

---

## 8. Safe Testing & Sample Data

- All test fixtures and demonstration datasets **MUST** use synthetic mock data only.
- Real student records **MUST NOT** be used for testing, demos, or screenshots.
- All mock data **MUST** be clearly labeled as sample/approximate data in the UI and documentation.
- Production or personal credentials **MUST NOT** be copied into local testing environments.
- Screenshots, screen recordings, and documentation **MUST** be inspected before committing to confirm they do not expose browser bookmarks, local usernames, file paths, emails, or student IDs.
- Example commands and code snippets **MUST NOT** contain real credentials or personal identifiers.

---

## 9. Dependency & Third-Party Security

Before adding any third-party package to `requirements.txt`:

- **MUST** review the package's purpose, maintainer reputation, and repository activity.
- **MUST** check for known vulnerabilities (e.g., via GitHub Advisories or `pip-audit`).
- **MUST NOT** install abandoned, typo-squatted, or suspicious packages.
- **MUST** update dependencies promptly when security vulnerabilities are disclosed.
- **SHOULD** review package installation scripts and required permissions when evaluating unfamiliar libraries.

---

## 10. Security Incident Response

If sensitive data or credentials are accidentally committed or pushed:

1. **Stop Further Publication:** Halt any ongoing pushes, deployments, or pull requests.
2. **Revoke or Rotate Immediately:** Invalidate and rotate any exposed credentials, tokens, or passwords immediately. *Deleting a secret from a commit does not invalidate it.*
3. **Investigate Access:** Check account audit logs or service dashboards for unauthorized usage.
4. **Remove from Repository & History:** Remove the sensitive content from the working tree and rewrite Git history (e.g., using `git filter-repo`) to purge it from past commits.
5. **Audit All References:** Inspect all branches, tags, releases, CI/CD logs, forks, and cached copies.
6. **Verify Remediation:** Re-scan the repository and full Git history to confirm the sensitive content is no longer accessible.
7. **Document Safely:** Record the incident, root cause, and remediation steps without reproducing the exposed secret or PII.

---

## 11. Mandatory Pre-Push Checklist

Before every `git push` to a public repository, contributors **MUST** complete all checks below:

- [ ] **Check working tree status:**
  ```bash
  git status
  ```
- [ ] **Inspect all staged changes line-by-line:**
  ```bash
  git diff --cached
  ```
- [ ] **Inspect all tracked files to confirm no ignored or sensitive files are tracked:**
  ```bash
  git ls-files
  ```
- [ ] **Review `.gitignore`:** Confirm environment files, virtual environments, caches, logs, and IDE folders are excluded.
- [ ] **Scan current files and Git history for secrets (if Gitleaks is installed):**
  ```bash
  gitleaks detect --source . --verbose
  ```
- [ ] **Inspect for PII & local machine leaks:** Confirm no student registration numbers, personal emails, phone numbers, or absolute paths (e.g., `C:\Users\<username>\...`) appear in code, docs, or screenshots.
- [ ] **Review dependencies & configuration:** Confirm `requirements.txt` contains only verified, necessary packages and no `.env` files exist.
- [ ] **Review GitHub Actions workflows (if present):** Confirm least-privilege permissions and no secret logging.
- [ ] **Confirm public scope:** Verify only intended public source files are included in the commit.
- [ ] **Post-publication verification:** Open the repository URL in a **logged-out or private/incognito browser window** to verify public visibility and confirm no unintended files are exposed.

---

## 12. Security Reporting

If you discover a security vulnerability or accidental exposure of sensitive information in this repository:

- **MUST NOT** disclose sensitive details, credentials, or exploit steps in public GitHub Issues or Pull Requests.
- **RECOMMENDED:** Report the issue privately using **GitHub Private Vulnerability Reporting** under the repository's **Security** tab (when enabled).