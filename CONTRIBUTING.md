# Contributing to Pitwall

Thanks for helping make Pitwall better. Whether you're fixing a bug, improving an analysis, or making the project easier to understand, your contribution is welcome. 🏁

## Before You Start

For small fixes, feel free to open a pull request.

For a larger change or a new feature, please open an issue first so we can discuss the idea before you put in the work.

## Set Up the Project

Fork the repository, then clone your fork:

```bash
git clone https://github.com/c0ldstart/Pitwall.git
cd Pitwall
```

On Windows, create a virtual environment and install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run Pitwall:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Make Your Changes

Create a branch for your work:

```bash
git switch -c your-branch-name
```

Keep changes focused and use clear names for functions, variables, and commits. If you're changing an analysis or calculation, include a test where practical.

Pitwall currently uses simulated data. Keep demo data clearly labelled, preserve the delta convention, and mark unavailable channels as missing instead of replacing them with zeroes.

## Run the Tests

Install `pytest` if you don't already have it:

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
```

Run the test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Open a Pull Request

1. Commit your changes and push your branch to your fork.
2. Open a pull request against Pitwall's `main` branch.
3. Explain what changed, why you made the change, and how you tested it.
4. Link any related issue and include screenshots if they help explain a visual change.

## Report a Bug

When opening an issue, include:

- What you expected to happen.
- What happened instead.
- Steps to reproduce the problem.
- Your operating system and Python version.
- Any relevant error messages or screenshots.

Please remove API keys, tokens, and other private information before sharing logs.

## License

By contributing, you agree that your contributions will be licensed under Pitwall's [GNU General Public License v3.0](LICENSE.md).
