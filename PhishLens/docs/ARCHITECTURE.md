# PhishLens technical design

## Architecture

```mermaid
flowchart TD
    A[Local EML or TXT] --> B[EmailParser]
    B --> C[EmailRecord]
    D[Local rule JSON] --> E[RiskEngine]
    L[Look-alike comparison] --> E
    C --> E
    E --> F[Sender, body, URL and attachment indicators]
    F --> G[Weighted assessment]
    G --> H[Terminal]
    G --> I[JSON and CSV exporter]
```

## Responsibility boundaries

- Parser: validates local input and transforms it into internal data models.
- Analyzer: deterministic observations and calculations, independent of terminal input.
- Look-alike comparison: compares one host with the trusted domains and returns the domain and trick, with no knowledge of emails or scores.
- Reporter: creates a unique report directory and exports selected structured outputs.
- Main and UI: application initialization, menu navigation, error feedback and user confirmation.
- Tests: deterministic synthetic data and isolated temporary report directories.

## Parsing and detection

The parser uses Python's email package and an HTMLParser subclass to collect MIME header values, visible body text, attachment filenames and anchor destinations. HTML is never rendered; attachments are not saved or executed. URLs are inspected using urllib.parse only; no URL is resolved or opened.

The RiskEngine normalizes domain comparisons to lowercase and applies literal keyword expressions with word boundaries. An anchor with a URL-like label produces a display mismatch when the scheme, hostname, port, path or query differs from the destination. A label without a scheme, such as `www.example.com/help`, is compared by hostname when it starts with `www.` or names a trusted domain. Multiple references can trigger one rule per message, preventing repetitive links from inflating the score.

`src/lookalike.py` checks three tricks in order. First it decodes punycode and maps look-alike characters and pairs (`1` to `l`, `rn` to `m`, Cyrillic `а` to `a`) to one form, then compares the last labels with each trusted domain. Next it looks for a trusted domain followed by more labels. Last it accepts one insertion, deletion, change or swap in the main name when the ending is the same. The character table covers common Latin look-alikes only. Descriptions name the trusted domain from the rules, never the domain found in the message, so reports stay free of message data.

Edit config/rules.json to define expected domains, keyword groups, extension types, URL length and risk weights. The file is local and must contain nonnegative integer weights. The sample domain list is fictional.

## Input and output records

EmailRecord holds transient metadata and plaintext. Finding records contain indicator ID, component, description, integer contribution and suggested action. The report deliberately serializes only findings and score, rather than full message metadata.

```mermaid
flowchart LR
    M[Email components] --> S[Sender check]
    M --> K[Keyword check]
    M --> U[URL structure check]
    M --> A[Attachment filename check]
    S --> R[Aggregate weights]
    K --> R
    U --> R
    A --> R
    R --> C[Clamp 0–100 and classify]
```


## Interpretation and operational boundaries

Each configured indicator contributes once per category. Scores are capped at 100: LOW 0–29, MEDIUM 30–59, HIGH 60–100. These are educational weights, not probabilities. Organization domains represent the supplied classroom baseline, not a global trust list. Compare suspicious requests through a known independent channel.

All inputs remain local. No network or system configuration operations are performed in normal use. The technical diagrams describe implemented data flow; conceptual artwork is illustrative rather than an application screenshot.
