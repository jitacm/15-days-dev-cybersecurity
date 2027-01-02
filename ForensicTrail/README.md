# ForensicTrail — Digital Evidence Integrity and Timeline Review

![ForensicTrail original technical illustration](assets/images/banner.png)

**JIT ACM · 15 Days Dev Challenge 2026**  
**Difficulty:** Intermediate | **Domain:** Digital Forensics | **Runtime:** Python 3.10+

## Problem statement

A forensic reviewer must establish whether supplied evidence bytes match a known reference, inspect custody records for consistency and reconstruct events in time order. ForensicTrail supports a reproducible classroom review of supplied local case files.

## Implemented functionality

- Load case JSON, evidence paths, timezone-aware event CSV and local custody JSON.
- Hash each regular evidence file with SHA-256 in blocks without modifying input bytes.
- Compare with supplied reference hashes; flag missing or differing evidence.
- Validate sequential hash-linked custody records and detect changed entries or chronological inconsistencies.
- Sort event metadata by UTC timestamp, summarize categories and export integrity, custody and timeline reports.

## How it works

![Conceptual illustration: Evidence is registered, hashed and associated with a chronological sequence of custody records.](assets/images/concept.png)

Evidence is registered, hashed and associated with a chronological sequence of custody records.

See [technical design](docs/ARCHITECTURE.md) for architecture, algorithms and Mermaid diagrams.

## Quick start

Open a terminal in the `ForensicTrail` directory. Create and use a local virtual environment.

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
python main.py --input data/samples/case/case-review.json --export
```

## Input and sample dataset

A case JSON contains case_id, evidence array of id/path/sha256, events CSV reference, and custody JSON reference. Relative paths must remain inside the case directory; directory escape paths and symlinks resolving outside are rejected. Timestamps must specify a timezone (e.g. 2026-12-30T04:00:00Z). The sample comparison case contains a mismatched reference and an altered custody entry by design.

Default sample: `data/samples/case/case.json`. Input data is read only during normal operation.

## Reports and interpretation

`case_summary.json`, `integrity.csv`, `custody.csv`, `timeline.csv`. Evidence contents and free-text event descriptions are not exported.

Each export creates a fresh run directory beneath `reports/`. Existing reports and input files are not overwritten.

SHA-256 equality demonstrates byte consistency with a supplied reference, not source authenticity, forensic acquisition validity, legal chain of custody or proof against a maliciously rewritten ledger. The chain check assumes a trusted reference and verifies internal consistency, not signatures. Use only synthetic classroom evidence.

## Source layout

`main.py` initializes navigation; `src/` contains parser, analysis, model, UI, utility and report modules.
Key files: src/evidence_parser.py · src/models.py · src/integrity.py · src/analyzer.py · src/reporter.py.

- `data/samples/` — synthetic input fixtures.
- `assets/images/` — original generated banner and concept illustration.
- `docs/` — architecture and technical notes.
- `tests/` — automated verification and test cases.
- `reports/` — generated outputs (ignored by Git).

## Testing

```bash
python -m unittest discover -v
```

Review matching evidence and ledger, deliberately mismatched reference and altered custody entry, UTC ordering, path escape rejection and redacted report exports. Read [test cases](tests/TEST_CASES.md) for details.

## Defensive educational use

Use only synthetic or authorized local educational data. This project is an offline learning tool, not a certified security product.
Analysis does not authorize access to third-party systems, opening suspicious links, executing attachments, installing analyzed packages, or changing a real firewall.
Do not submit credentials, private communications, or production evidence in project issues or pull requests.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for development and testing standards.
