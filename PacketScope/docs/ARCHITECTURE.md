# PacketScope technical design

## Architecture

```mermaid
flowchart TD
    A[Local classic PCAP] --> B[Record validation]
    B --> C[Scapy RawPcapReader]
    C --> D[Header-only decoding]
    D --> E[PacketRecord]
    F[Interval configuration] --> G[TrafficAnalyzer]
    E --> G
    G --> H[Terminal statistics]
    G --> I[JSON, CSV and four PNG charts]
```

## Responsibility boundaries

- Parser: validates local input and transforms it into internal data models.
- Analyzer: deterministic observations and calculations, independent of terminal input.
- Reporter: creates a unique report directory and exports selected structured outputs.
- Main and UI: application initialization, menu navigation, error feedback and user confirmation.
- Tests: deterministic synthetic data and isolated temporary report directories.

## Record processing

A first pass validates the 24-byte global header and every 16-byte record header against the capture's declared byte order, timestamp resolution, Ethernet link type and lengths. Scapy RawPcapReader then streams the raw records without initializing Scapy's live packet layer modules. Python struct and ipaddress interpret basic Ethernet, IPv4, IPv6, ARP and transport headers.

The analyzer retains bounded metadata rows for later CSV reports, groups directional endpoint pairs using source/destination, and counts protocol categories exclusively. Basic IP headers are supported. Other encapsulations and extension headers are represented conservatively as Other where applicable; ports are not inferred from non-initial IPv4 fragments.

## Time and chart semantics

Packet count and captured byte count are summed by integer floor of (timestamp minus earliest timestamp) divided by interval seconds. Only occupied buckets are stored; numeric chart axes preserve gaps. Average rate uses capture span, not the configured interval. Communication charts show up to ten highest-frequency pairs.

Settings in config/settings.json define interval_seconds and packet_threshold as positive integers. Matplotlib uses the Agg backend for headless PNG export.

```mermaid
flowchart LR
    P[Packet metadata] --> C[Exclusive protocol category]
    P --> E[Directed endpoint pair]
    P --> T[Relative time bucket]
    C --> X[Counts]
    E --> Y[Packets and captured bytes]
    T --> Z[Threshold comparison]
```


## Interpretation and operational boundaries

Each packet belongs to exactly one category. TCP or UDP records using port 53 are labelled DNS by educational port heuristic; this does not validate a DNS message. Other categories are TCP, UDP, ICMP, ARP and Other. Captured bytes include Ethernet frame bytes, not wire overhead. Rate is bytes divided by duration; a zero-duration sample has an undefined rate. Interval buckets start at the first recorded timestamp; empty buckets are implicit. Only volumes greater than the configured threshold are flagged.

All inputs remain local. No network or system configuration operations are performed in normal use. The technical diagrams describe implemented data flow; conceptual artwork is illustrative rather than an application screenshot.
