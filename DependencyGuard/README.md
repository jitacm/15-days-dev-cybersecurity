# DependencyGuard — Offline Software Supply Chain Review

![DependencyGuard original technical illustration](assets/images/banner.png)

**JIT ACM · 15 Days Dev Challenge 2026**  
**Difficulty:** Intermediate | **Domain:** Software Supply Chain Security | **Runtime:** Python 3.10+

## Problem statement

Application maintainers need a reliable inventory of declared dependencies and an understandable way to compare versions against advisory information. This project demonstrates a local, fictional advisory review without downloading or installing analyzed packages.

## Implemented functionality

- Parse requirements-style TXT declarations and JSON exact-version inventories using Packaging.
- Normalize package names according to Packaging; flag duplicate names, unsupported entries, conditional declarations and unpinned versions.
- Compare exact unconditional versions against fictional advisory ranges and reference versions.
- Display severity distribution, advisory matches and declaration quality.
- Export local inventory, indicator and JSON analysis reports.

## How it works

![Conceptual illustration: Dependency declarations are compared with a local advisory snapshot and reference versions.](assets/images/concept.png)

Dependency declarations are compared with a local advisory snapshot and reference versions.

See [technical design](docs/ARCHITECTURE.md) for architecture, algorithms and Mermaid diagrams.

## Quick start

Open a terminal in the `DependencyGuard` directory. Create and use a local virtual environment.

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On Windows Command Prompt: `.venv\Scripts\activate.bat`. On macOS/Linux: `source .venv/bin/activate`.
If activation is unavailable, invoke the Python executable inside the environment directly.

```bash
python -m pip install -r requirements.txt
python main.py
```

Select the numbered menu option to load a local input. Leave the path prompt blank to load the packaged sample.
Non-interactive commands:

```bash
python main.py --sample
python main.py --sample --export
python main.py --input data/samples/inventory.json --export
```

## Input and sample dataset

TXT: one PEP 508-style requirement per line; JSON: object with a dependencies array, each entry containing string name and version. Files are bounded at 2 MB. The sample requirements files contain fictional packages and must not be installed. Advisory data uses clearly marked synthetic-educational records, with local EDU IDs, package name, affected version range, reference version and severity.

Default sample: `data/samples/requirements-review.txt`. Input data is read only during normal operation.

## Reports and interpretation

`analysis.json`, `inventory.csv`, `findings.csv` with normalized names, declared versions/specifiers, and observation explanations.

Each export creates a fresh run directory beneath `reports/`. Existing reports and input files are not overwritten.

A match means that a supplied exact declared version falls within a fictional configured range, not that a real package has a vulnerability. A version below a reference is not necessarily insecure. Conditional, direct-reference, malformed and non-exact entries require context rather than guessing an installed version. Unknown catalog coverage is not evidence of safety.

## Source layout

`main.py` initializes navigation; `src/` contains parser, analysis, model, UI, utility and report modules.
Key files: src/manifest_parser.py · src/models.py · src/analyzer.py · src/reporter.py · config/settings.json.

- `data/samples/` — synthetic input fixtures.
- `assets/images/` — original generated banner and concept illustration.
- `docs/` — architecture and technical notes.
- `tests/` — automated verification and test cases.
- `reports/` — generated outputs (ignored by Git).

## Testing

```bash
python -m unittest discover -v
```

Check affected range and fixed reference boundary, duplicates/unpinned/conditional/unsupported indicators, JSON inventory export, and direct URL reference handling. Read [test cases](tests/TEST_CASES.md) for details.

## Defensive educational use

Use only synthetic or authorized local educational data. This project is an offline learning tool, not a certified security product.
Analysis does not authorize access to third-party systems, opening suspicious links, executing attachments, installing analyzed packages, or changing a real firewall.
Do not submit credentials, private communications, or production evidence in project issues or pull requests.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for development and testing standards.
