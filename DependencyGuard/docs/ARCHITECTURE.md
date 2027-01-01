# DependencyGuard technical design

## Architecture

```mermaid
flowchart TD
    A[Local TXT or JSON manifest] --> B[ManifestParser]
    B --> C[Normalized declarations]
    D[Fictional advisory and reference catalog] --> E[DependencyAnalyzer]
    C --> E
    E --> F[Version range, duplicate and quality observations]
    F --> G[Terminal and structured reports]
```

## Responsibility boundaries

- Parser: validates local input and transforms it into internal data models.
- Analyzer: deterministic observations and calculations, independent of terminal input.
- Reporter: creates a unique report directory and exports selected structured outputs.
- Main and UI: application initialization, menu navigation, error feedback and user confirmation.
- Tests: deterministic synthetic data and isolated temporary report directories.

## Comparison model

Packaging Requirement parses a declaration; canonicalize_name maps equivalent name spellings to a common key. Packaging Version and SpecifierSet handle semantic version comparison rather than lexical string ordering. A declared version is exact only when it has a single == specifier without a wildcard. Environment markers are recorded without evaluation. Direct references and unsupported pip options are recorded as unresolved without opening or following them.

DependencyAnalyzer compares unconditional exact pins with local advisory ranges, records older reference versions, and counts repeated normalized names. Multiple distinct unconditional exact pins are marked REVIEW REQUIRED. Advisory records are explicitly fictional; no external services are called.

## Schema

The JSON inventory example contains a dependencies array of {name, version} objects. The catalog contains dataset, date, reference_versions and advisories. Each advisory contains id, package, affected, reference_version, severity and description. Keep any supplied catalog synthetic.

```mermaid
flowchart TD
    A[Declaration] --> B{Exact unconditional pin?}
    B -- Yes --> C[Compare against local specifier range]
    B -- No --> D[Record review observation]
    C --> E{Range match?}
    E -- Yes --> F[Explain fictional advisory match]
    E -- No --> G[Record reference or coverage context]
```


## Interpretation and operational boundaries

A match means that a supplied exact declared version falls within a fictional configured range, not that a real package has a vulnerability. A version below a reference is not necessarily insecure. Conditional, direct-reference, malformed and non-exact entries require context rather than guessing an installed version. Unknown catalog coverage is not evidence of safety.

All inputs remain local. No network or system configuration operations are performed in normal use. The technical diagrams describe implemented data flow; conceptual artwork is illustrative rather than an application screenshot.
