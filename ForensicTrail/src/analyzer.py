"""Combine integrity, chain validation and time-ordered event analysis."""

from collections import Counter
from dataclasses import asdict

from .integrity import IntegrityVerifier


class CaseAnalyzer:
    def analyze(self, case):
        case_id, evidence, events, ledger = case
        verifier = IntegrityVerifier()
        hashes = verifier.verify(evidence)
        custody = verifier.verify_ledger(ledger, {item.identifier for item in evidence})
        timeline = [asdict(event) for event in events]
        return {
            "summary": {
                "case": case_id,
                "evidence_items": len(hashes),
                "evidence_requiring_review": sum(
                    r["status"] != "MATCH" for r in hashes
                ),
                "custody_records": len(ledger),
                "custody_requiring_review": sum(
                    r["status"] != "MATCH" for r in custody
                ),
                "timeline_events": len(events),
            },
            "integrity": hashes,
            "custody": custody,
            "timeline": timeline,
            "categories": [
                {"category": k, "events": v}
                for k, v in sorted(Counter(event.category for event in events).items())
            ],
            "note": "Hash matches establish consistency with a supplied reference, not authenticity or legal custody.",
        }
