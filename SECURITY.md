# Security Policy

## Reporting a Vulnerability

If you find a security vulnerability in Pitwall, please report it privately. Do not include vulnerability details, credentials, or exploit code in a public issue.

Go to [Pitwall's security advisories](https://github.com/c0ldstart/Pitwall/security/advisories) and select **Report a vulnerability**. If that option is unavailable, open an issue asking for a private security contact without sharing any details of the vulnerability.

Please include:

- A clear description of the issue and its potential impact.
- The affected version or commit.
- Steps to reproduce the issue using test data.
- Your operating system and Python version, if relevant.

Please don't include real API keys, passwords, tokens, or other sensitive information in your report.

## What to Expect

The maintainer will review the report, follow up if more information is needed, and work on a fix when appropriate. Please allow time for the issue to be addressed before sharing details publicly.

Security fixes will be considered for the latest release and the `main` branch on a best-effort basis.

## Dependency monitoring

Dependabot checks Python dependencies and GitHub Actions for version updates each week. The [Dependency audit workflow](.github/workflows/dependency-audit.yml) checks the dependency tree resolved from `requirements.txt` for known vulnerabilities using pip-audit on Linux with Python 3.11. It runs on pushes and pull requests targeting `main`, weekly, and on manual request.

Review audit failures and dependency update pull requests before releasing. Dependabot vulnerability alerts and security update pull requests must also be enabled in the repository's security settings. These automated checks do not cover every installed version, platform, or the locally bundled Three.js file.

## Embedded web views

Each chart, car scene, and report uses an isolated off-the-record Qt WebEngine profile. The application restricts page navigation and resource requests to its assigned generated HTML document and in-memory rendering resources. External URLs, other local files, popups, browser downloads, file selection, and device permission requests are blocked. Local storage, clipboard scripting, plugins, and DNS prefetch are disabled. Plotly and Three.js run locally; the bundled Three.js script is embedded in the generated car HTML. JavaScript is disabled in reports, and WebGL is enabled only for the car and track views. Native CSV and PDF exports remain available.

These controls reduce the embedded browser's attack surface; they do not replace Chromium's sandbox or operating-system protections. Keep Qt patched and review new HTML or data inputs before displaying them.

## CSV exports

CSV exports use three fixed filenames and exclusive file creation. Existing files, directories, and symbolic links at those names are rejected, including entries created after the initial check. If an I/O error occurs, the application reports any newly created files that may be incomplete instead of attempting to remove them.

## Exposed Credentials

If you discover a credential exposed in the repository, report it privately and avoid sharing it further. The owner of the credential should revoke or rotate it; deleting it from a file alone does not make it safe.

Thank you for helping keep Pitwall secure.
