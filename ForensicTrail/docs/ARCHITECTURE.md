# ForensicTrail technical design

## Architecture

```mermaid
flowchart TD
    A[Case manifest] --> B[CaseParser]
    B --> C[Local evidence files]
    B --> D[Custody ledger]
    B --> E[Timestamped events]
    C --> F[SHA-256 compare]
    D --> G[Hash chain verification]
    E --> H[UTC normalization and ordering]
    F --> I[CaseAnalyzer]
    G --> I
    H --> I
    I --> J[Terminal, JSON and CSV]
```

## Responsibility boundaries

- Parser: validates local input and transforms it into internal data models.
- Analyzer: deterministic observations and calculations, independent of terminal input.
- Reporter: creates a unique report directory and exports selected structured outputs.
- Main and UI: application initialization, menu navigation, error feedback and user confirmation.
- Tests: deterministic synthetic data and isolated temporary report directories.

## Evidence handling

CaseParser validates input references against the manifest directory. Evidence is opened in binary read mode, processed in 65,536-byte chunks, and compared with the manifest SHA-256 digest. Missing or unreadable files receive REVIEW REQUIRED without fabricating a digest. Event normalization converts timezone-aware ISO 8601 timestamps to UTC with fixed precision.

## Custody ledger

Each JSON ledger entry contains timestamp, evidence ID, actor, action, previous_hash and entry_hash. The first previous_hash is 64 zeroes. For each entry, calculate SHA-256 of UTF-8 canonical JSON of all fields except entry_hash, using sorted keys, compact separators and ASCII escaping. Verify the stored digest, prior link, known evidence ID and timestamp ordering. A broken link affects the trust status of subsequent records.

```mermaid
flowchart LR
    Z[Genesis: 64 zeroes] --> A[Entry 1 previous hash]
    A --> B[Entry 1 SHA-256]
    B --> C[Entry 2 previous hash]
    C --> D[Entry 2 SHA-256]
    D --> E[Next record]
```


## Interpretation and operational boundaries

SHA-256 equality demonstrates byte consistency with a supplied reference, not source authenticity, forensic acquisition validity, legal chain of custody or proof against a maliciously rewritten ledger. The chain check assumes a trusted reference and verifies internal consistency, not signatures. Use only synthetic classroom evidence.

All inputs remain local. No network or system configuration operations are performed in normal use. The technical diagrams describe implemented data flow; conceptual artwork is illustrative rather than an application screenshot.
