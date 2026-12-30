# PacketScope — Offline Network Traffic Analysis System

![PacketScope original technical illustration](assets/images/banner.png)

**JIT ACM · 15 Days Dev Challenge 2026**  
**Difficulty:** Intermediate | **Domain:** Defensive Network Monitoring | **Runtime:** Python 3.10+

## Problem statement

Packet captures can contain many records that are difficult to summarize manually. PacketScope turns supplied local Ethernet captures into descriptive traffic statistics and charts to support contextual network review.

## Implemented functionality

- Stream PCAP records using Scapy RawPcapReader and validate capture headers, lengths, record boundaries and empty captures.
- Extract timestamps, source and destination addresses, exclusive protocol category, transport ports and captured frame length.
- Generate summary, protocol distribution, directed endpoint communication and interval statistics.
- Flag packet-count intervals that exceed a configurable threshold; visualize four charts using Matplotlib.
- Export packet metadata CSV, summary JSON and PNG charts.

## How it works

![Conceptual illustration: Fictional endpoints exchange packets through a central network device; the analyzer observes supplied capture metadata only.](assets/images/concept.png)

Fictional endpoints exchange packets through a central network device; the analyzer observes supplied capture metadata only.

See [technical design](docs/ARCHITECTURE.md) for architecture, algorithms and Mermaid diagrams.

## Quick start

Open a terminal in the `PacketScope` directory. Create and use a local virtual environment.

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
python main.py --input data/samples/short.pcap --export
```

## Input and sample dataset

Classic PCAP v2.4 with Ethernet link type and snap length up to 65,535 bytes, at most 100,000 records. Samples include campus.pcap (30 records), short.pcap (3), and deliberately empty and truncated PCAP fixtures for validation. Packets use reserved documentation addresses; checksums and payload content are educational and are not intended for transmission. The fixture generator writes local binary data only.

Default sample: `data/samples/campus.pcap`. Input data is read only during normal operation.

## Reports and interpretation

`analysis.json` (summary, protocol distribution, conversations, interval observations); `packets.csv` (header metadata); `protocols.png`, `packets_timeline.png`, `bytes_timeline.png`, `communications.png`.

Each export creates a fresh run directory beneath `reports/`. Existing reports and input files are not overwritten.

Each packet belongs to exactly one category. TCP or UDP records using port 53 are labelled DNS by educational port heuristic; this does not validate a DNS message. Other categories are TCP, UDP, ICMP, ARP and Other. Captured bytes include Ethernet frame bytes, not wire overhead. Rate is bytes divided by duration; a zero-duration sample has an undefined rate. Interval buckets start at the first recorded timestamp; empty buckets are implicit. Only volumes greater than the configured threshold are flagged.

## Source layout

`main.py` initializes navigation; `src/` contains parser, analysis, model, UI, utility and report modules.
Key files: src/pcap_parser.py · src/models.py · src/analyzer.py · src/reporter.py · config/settings.json.

- `data/samples/` — synthetic input fixtures.
- `assets/images/` — original generated banner and concept illustration.
- `docs/` — architecture and technical notes.
- `tests/` — automated verification and test cases.
- `reports/` — generated outputs (ignored by Git).

## Testing

```bash
python -m unittest discover -v
```

Validate 30 packets and five protocol groups of six each; assert totals agree across buckets/conversations; flag the burst; reject invalid captures and threshold; create four PNG charts and preserve input bytes. Read [test cases](tests/TEST_CASES.md) for details.

## Defensive educational use

Use only synthetic or authorized local educational data. This project is an offline learning tool, not a certified security product.
Analysis does not authorize access to third-party systems, opening suspicious links, executing attachments, installing analyzed packages, or changing a real firewall.
Do not submit credentials, private communications, or production evidence in project issues or pull requests.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for development and testing standards.
