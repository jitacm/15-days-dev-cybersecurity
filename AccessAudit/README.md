![AccessAudit — File Permission Security Analyzer](assets/banner.svg)

# AccessAudit — File Permission Security Analyzer

`Python 3.10+` · `Cybersecurity` · `Standard Library`

## Overview and problem statement

Incorrectly configured file permissions can expose data to unexpected users
or permit unwanted changes to shared resources. AccessAudit is a read-only
command-line learning project that lists the permission mode of entries in a
selected local directory and highlights simple conditions that deserve review.
The initial implementation does not modify permissions or inspect file content.

## Objectives and learning outcomes

- Understand file ownership, permission bits and access control.
- Distinguish regular files, directories, symbolic links and special files.
- Read filesystem metadata safely without following final-entry symlinks.
- Practice bitwise operations, pathlib, exception handling and modular Python.
- Interpret security observations carefully rather than treating every broad
  permission as a confirmed vulnerability.

## Technology

| Module | Purpose |
|---|---|
| Python 3.10+ | Runtime and control flow |
| pathlib | Platform-aware path handling |
| os | Identify platform |
| stat | Inspect file types and mode bits |
| unittest | Starter regression tests |

There are no external packages, API keys, databases or network services.

## Current functionality

| Menu | Purpose |
|---|---|
| 1 | Choose an authorized local directory and scan direct children. |
| 2 | Scan the provided synthetic sample directory. |
| 3 | Display counts from the latest successful scan. |
| 4 | Exit. |

Results show names, type, symbolic mode (for example `-rw-r--r--`) and
contextual review notices. The summary counts files, directories, links or
special files, entries flagged for review and entries that could not be read.
A failed new scan clears the previous summary.

## How permissions work

On POSIX systems, mode bits describe access granted to owner, group and others.
Read (r), write (w) and execute (x) have different meanings for files and
directories; directory execute means search/traverse. For example, mode 0644
usually represents owner read/write and group/others read. Permission bits are
not the same thing as effective access: ownership, groups, ACLs, mount options,
sticky bits and privileges can change results.

AccessAudit reports the presence of group/other write permission and set-ID bits
on regular files. The tool does not conclude that the settings are actually
unsafe; it suggests human review. A normal collaborative directory may be
intentionally group-writable.

| Observation | Meaning |
|---|---|
| Group writable | Review who belongs to the owning group. |
| Other writable | Review whether general write access is intended. |
| Set-user-ID / set-group-ID | Review why a regular file carries this bit. |
| Symlink or special file | Entry is not followed or inspected further. |
| Windows mode | Approximate mode representation; Windows ACLs are not evaluated. |

## Architecture

```mermaid
flowchart TD
    A[Select directory] --> B[Validate path]
    B --> C[Inspect direct entries]
    C --> D[Read mode bits]
    D --> E[Apply review rules]
    E --> F[Display entries and counts]
```

```text
AccessAudit/
├── assets/banner.svg
├── src/
│   ├── __init__.py
│   ├── auditor.py
│   └── display.py
├── samples/
│   ├── notes.txt
│   ├── policy.txt
│   └── team/example.txt
├── tests/
│   ├── test_auditor.py
│   └── test_main.py
├── main.py
├── requirements.txt
├── .gitignore
├── README.md
└── CONTRIBUTING.md
```

| File | Responsibility |
|---|---|
| main.py | Menu, directory selection and current scan state |
| src/auditor.py | Metadata inspection, rule checks and count aggregation |
| src/display.py | Safe terminal rendering and summary presentation |
| samples/ | Non-sensitive practice documents |
| tests/test_auditor.py | Basic regression tests |
| tests/test_main.py | Menu recovery tests |

## Installation and running

Install Python 3.10 or newer. If using the domain repository:

```bash
git clone https://github.com/jitacm/15-days-dev-cybersecurity.git
cd 15-days-dev-cybersecurity/AccessAudit
python --version
python main.py
```

If the repository is already cloned, enter `AccessAudit` directly from its
root. On Linux/macOS use `python3 main.py` if `python` is unavailable.
On Windows use `py main.py` if necessary. Dependency installation is not needed.

## Usage example

1. Start the application and enter 2.
2. Review the displayed sample files and permission modes.
3. Enter 3 to view the latest counts.
4. On Linux/macOS, optionally create a temporary practice directory containing
   a synthetic file. Give it group-write permission using `chmod g+w` and see
   how the observation changes. Do not change actual system permissions or
   files you do not own.
5. Enter 4 to exit.

The sample contains two regular files and one subdirectory. The nested file is
not scanned. Permission modes depend on the platform and checkout settings.

## Testing

```bash
python -m compileall src main.py
python -m unittest discover -s tests -v
```

Test invalid directories, links, empty folders, permission flags, Unicode
filenames and repeated scans. POSIX-specific assertions are skipped on Windows
where appropriate.

## Privacy and limitations

- Scan only directories you own or have explicit authorization to inspect.
- The application does not read contents, change modes, transmit data or store
  reports. Filenames may still be private; avoid sharing raw output.
- It is non-recursive; ACLs, effective user access, inherited privileges,
  Windows security descriptors, remote filesystems and exploitability are not
  assessed. Concurrent file changes can alter observations.
- Findings are educational heuristics, not a certification or security audit.

## Contribution opportunities

Recursive scans, platform-specific checks, recommendations, permission
comparisons, configurable rules, CSV/JSON reports, risk classifications,
dashboard improvements and stronger test coverage are open for development.
See [CONTRIBUTING.md](CONTRIBUTING.md) for actionable requirements.

## Troubleshooting

- **No inspectable entries:** the folder may be empty.
- **Scan failed:** check path spelling, access permissions and whether it is a
  symbolic link. If the path starts with `~`, enter the full path instead.
- **Windows warnings absent:** only approximate modes are displayed; no POSIX
  risk classification is applied on Windows.

## Learning resources

- [Python pathlib](https://docs.python.org/3/library/pathlib.html)
- [Python stat](https://docs.python.org/3/library/stat.html)
- [Python unittest](https://docs.python.org/3/library/unittest.html)

Developed for the JIT ACM 15 Days Dev Challenge 2026. This project is a
defensive cybersecurity educational utility.
