# PhishLens — Phishing Email Detection and Awareness System

![PhishLens original technical illustration](assets/images/banner.png)

**JIT ACM · 15 Days Dev Challenge 2026**  
**Difficulty:** Intermediate | **Domain:** Email Security and Social Engineering Awareness | **Runtime:** Python 3.10+

## Problem statement

People receive messages with unusual sender metadata, misleading link labels or urgent language. A local review tool helps explain which components merit independent verification, without opening links or running attachments.

## Implemented functionality

- Structured MIME email and plain text parsing with graceful handling of missing headers.
- Sender domain and Reply-To comparison against a configurable fictional organization list.
- Look-alike domain checks for the sender, Reply-To and links, with the imitated domain and the trick explained.
- Configurable keyword-based language observations, offline URL structure checks, and filename-only attachment review.
- Weighted 0–100 educational score and component-level explanations with defensive verification actions.
- Terminal analysis with JSON and CSV indicator exports that omit message addresses, body, URLs and attachment names.

## How it works

![Conceptual illustration: Email anatomy: sender, subject, body, links and attachment indicators are reviewed independently.](assets/images/concept.png)

Email anatomy: sender, subject, body, links and attachment indicators are reviewed independently.

See [technical design](docs/ARCHITECTURE.md) for architecture, algorithms and Mermaid diagrams.

## Quick start

Open a terminal in the `PhishLens` directory. Create and use a local virtual environment.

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
python main.py --input data/samples/normal/college-announcement.eml --export
```

## Input and sample dataset

Use a locally saved `.eml` or `.txt` file (up to 5 MiB). Plain text may include email-style headers or only a body. The packaged 25 examples are grouped in `normal/`, `review_required/` and `malformed/`. The expected indicator map is `data/samples/expected_findings.json`.

Default sample: `data/samples/review_required/reply-mismatch.eml`. Input data is read only during normal operation.

## Reports and interpretation

`analysis.json` contains score, severity, indicator metadata and verification actions. `findings.csv` contains component, indicator, description, points and action. Links are defanged when shown in the terminal.

Each export creates a fresh run directory beneath `reports/`. Existing reports and input files are not overwritten.

### Look-alike domains

A domain is compared with `expected_domains` in `config/rules.json`. The comparison is offline.

| Trick | Example for `example.com` |
|---|---|
| Characters that look alike, including punycode | `examp1e.com`, `exarnple.com`, `xn--exmple-4nf.com` |
| The trusted name placed inside another domain | `example.com.login.test` |
| A one-character spelling change | `exmple.com`, `exmaple.com` |

Real subdomains such as `mail.example.com` are not reported. The spelling rule needs a name of at least five letters and the same ending, so `example.net` stays an ordinary outside domain. A real organization can have a similar name, so treat a match as a reason to check, not as proof.

The weights are `lookalike_sender`, `lookalike_reply` and `lookalike_url`. A custom `rules.json` needs these three keys.

Each configured indicator contributes once per category. Scores are capped at 100: LOW 0–29, MEDIUM 30–59, HIGH 60–100. These are educational weights, not probabilities. Organization domains represent the supplied classroom baseline, not a global trust list. Compare suspicious requests through a known independent channel.

## Source layout

`main.py` initializes navigation; `src/` contains parser, analysis, model, UI, utility and report modules.
Key files: src/email_parser.py · src/lookalike.py · src/models.py · src/risk_engine.py · src/reporter.py · config/rules.json.

- `data/samples/` — synthetic input fixtures.
- `assets/images/` — original generated banner and concept illustration.
- `docs/` — architecture and technical notes.
- `tests/` — automated verification and test cases.
- `reports/` — generated outputs (ignored by Git).

## Testing

```bash
python -m unittest discover -v
```

All sample expectations are checked, normal fixtures have no indicators, score is bounded, missing input raises an error, reports exclude sender metadata and exports do not overwrite prior output. Look-alike rules are tested against imitations and ordinary domains. Read [test cases](tests/TEST_CASES.md) for details.

## Defensive educational use

Use only synthetic or authorized local educational data. This project is an offline learning tool, not a certified security product.
Analysis does not authorize access to third-party systems, opening suspicious links, executing attachments, installing analyzed packages, or changing a real firewall.
Do not submit credentials, private communications, or production evidence in project issues or pull requests.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for development and testing standards.
